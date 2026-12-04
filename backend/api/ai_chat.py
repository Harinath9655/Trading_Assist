
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from api.auth_dependency import get_db, get_current_user
from database.models import User, TradingPreference, AIPreference

from ai.chat_engine import get_chat_response
from ai.trade_intent import detect_trade_intent

from service.paper_trading_service import (
    create_pending_paper_trade,
    confirm_pending_paper_trade,
    cancel_pending_paper_trade
)
from ai.portfolio_intent import detect_portfolio_intent

from service.paper_trading_service import (
    get_active_paper_session,
    get_paper_portfolio,
    get_transaction_history
)

router = APIRouter()


# =====================================
# REQUEST MODELS
# =====================================

class ChatMessage(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        max_length=2000
    )


class TradeConfirmationRequest(BaseModel):
    confirmation_id: int = Field(gt=0)


class TradeCancellationRequest(BaseModel):
    confirmation_id: int = Field(gt=0)


# =====================================
# MILO CHAT
# =====================================

@router.post("/ai-chat")
def chat(
    payload: ChatMessage,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    message = payload.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    # =====================================
    # 1. DETECT EXPLICIT BUY / SELL COMMANDS
    # =====================================

    trade_intent = detect_trade_intent(message)

    if trade_intent:

        try:
            result = create_pending_paper_trade(
                user_id=current_user.id,
                symbol=trade_intent["symbol"],
                transaction_type=trade_intent["transaction_type"],
                quantity=trade_intent["quantity"]
            )

            if not result.get("success"):
                return {
                    "success": False,
                    "reply": result.get("message"),
                    "pending_trade": None
                }

            return {
                "success": True,
                "reply": (
                    f"Please confirm your "
                    f"{trade_intent['transaction_type']} order for "
                    f"{trade_intent['quantity']} shares of "
                    f"{trade_intent['symbol']}."
                ),
                "pending_trade": result
            }

        except Exception as error:
            print("Pending trade creation error:", error)

            raise HTTPException(
                status_code=500,
                detail="Unable to create trade confirmation."
            )

    # =====================================
    # 2. GET TRADING PREFERENCES
    # =====================================

    trading_preference = (
        db.query(TradingPreference)
        .filter(
            TradingPreference.user_id == current_user.id
        )
        .first()
    )

    if not trading_preference:
        raise HTTPException(
            status_code=400,
            detail="Please save your trading preferences in Settings first."
        )

    # =====================================
    # 3. GET AI PREFERENCES
    # =====================================

    ai_preference = (
        db.query(AIPreference)
        .filter(
            AIPreference.user_id == current_user.id
        )
        .first()
    )

    ai_preferences = {
        "recommendation_style": (
            ai_preference.recommendation_style
            if ai_preference else "Balanced"
        ),

        "technical_analysis": (
            ai_preference.technical_analysis
            if ai_preference else True
        ),

        "news_analysis": (
            ai_preference.news_analysis
            if ai_preference else True
        ),

        "explanation_level": (
            ai_preference.explanation_level
            if ai_preference else "Detailed"
        )
    }

    # =====================================
    # 4. NORMAL AI CHAT / STOCK ANALYSIS
    # =====================================

    try:

        reply = get_chat_response(
            message,
            trading_preference=trading_preference,
            ai_preferences=ai_preferences
        )

        return {
            "success": True,
            "reply": reply,
            "pending_trade": None
        }

    except Exception as error:

        print("AI Chat API error:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to process your message right now."
        )


# =====================================
# CONFIRM PAPER TRADE
# =====================================

@router.post("/ai-chat/confirm-trade")
def confirm_trade(
    payload: TradeConfirmationRequest,
    current_user: User = Depends(get_current_user)
):

    try:
        result = confirm_pending_paper_trade(
            user_id=current_user.id,
            confirmation_id=payload.confirmation_id
        )

        if not result.get("success"):
            raise HTTPException(
                status_code=400,
                detail=result.get(
                    "message",
                    "Trade confirmation failed."
                )
            )

        return result

    except HTTPException:
        raise

    except Exception as error:
        print("Trade confirmation API error:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to execute the paper trade."
        )


# =====================================
# CANCEL PENDING PAPER TRADE
# =====================================

@router.post("/ai-chat/cancel-trade")
def cancel_trade(
    payload: TradeCancellationRequest,
    current_user: User = Depends(get_current_user)
):

    try:
        result = cancel_pending_paper_trade(
            user_id=current_user.id,
            confirmation_id=payload.confirmation_id
        )

        if not result.get("success"):
            raise HTTPException(
                status_code=400,
                detail=result.get(
                    "message",
                    "Trade cancellation failed."
                )
            )

        return result

    except HTTPException:
        raise

    except Exception as error:
        print("Trade cancellation API error:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to cancel the pending trade."
        )

    # =====================================
    # HANDLE PAPER PORTFOLIO QUESTIONS
    # =====================================

    portfolio_intent = detect_portfolio_intent(message)

    if portfolio_intent:

        active_session = get_active_paper_session(
            current_user.id
        )

        if not active_session:
            return {
                "success": False,
                "reply": (
                    "You don't have an active paper trading session. "
                    "Please create or select a session in Portfolio first."
                )
            }

        session_id = active_session["session_id"]

        # Get portfolio information
        portfolio = get_paper_portfolio(
            current_user.id,
            session_id
        )

        if not portfolio.get("success"):
            return {
                "success": False,
                "reply": portfolio.get(
                    "message",
                    "Unable to retrieve your paper portfolio."
                )
            }

        session = portfolio["session"]
        holdings = portfolio.get("holdings", [])

        # BALANCE
        if portfolio_intent == "BALANCE":

            reply = (
                "Your Paper Trading Balance\n\n"
                f"Available Cash: ₹{session['cash_balance']:,.2f}\n"
                f"Portfolio Value: ₹{session['portfolio_value']:,.2f}\n"
                f"Starting Capital: ₹{session['starting_capital']:,.2f}"
            )

        # HOLDINGS
        elif portfolio_intent == "HOLDINGS":

            if not holdings:
                reply = "You currently have no stocks in your paper portfolio."

            else:
                reply = "Your Current Paper Holdings\n\n"

                for holding in holdings:
                    reply += (
                        f"Stock: {holding['symbol']}\n"
                        f"Quantity: {holding['quantity']}\n"
                        f"Average Buy Price: ₹{holding['average_buy_price']:,.2f}\n"
                        f"Current Price: "
                        f"{'₹{:,.2f}'.format(holding['current_price']) if holding['current_price'] is not None else 'Unavailable'}\n"
                        f"Current Value: "
                        f"{'₹{:,.2f}'.format(holding['current_value']) if holding['current_value'] is not None else 'Unavailable'}\n\n"
                    )

        # PROFIT AND LOSS
        elif portfolio_intent == "PNL":

            reply = (
                "Your Paper Trading Profit & Loss\n\n"
                f"Invested Value: ₹{session['invested_value']:,.2f}\n"
                f"Current Holdings Value: ₹{session['current_holdings_value']:,.2f}\n"
                f"Total Portfolio P&L: ₹{session['total_pnl']:,.2f}\n"
                f"Return: {session['return_percentage']:.2f}%"
            )

        # TRANSACTION HISTORY
        elif portfolio_intent == "TRANSACTIONS":

            history = get_transaction_history(
                current_user.id,
                session_id
            )

            if not history.get("success"):
                reply = history.get(
                    "message",
                    "Unable to retrieve transaction history."
                )

            elif not history["transactions"]:
                reply = "You haven't executed any paper trades yet."

            else:
                reply = "Your Recent Paper Trades\n\n"

                for trade in history["transactions"][:10]:
                    reply += (
                        f"{trade['transaction_type']} "
                        f"{trade['quantity']} shares of "
                        f"{trade['symbol']}\n"
                        f"Price: ₹{trade['price']:,.2f}\n"
                        f"Amount: ₹{trade['total_amount']:,.2f}\n"
                        f"Realized P&L: ₹{trade['realized_pnl']:,.2f}\n\n"
                    )

        # COMPLETE PORTFOLIO SUMMARY
        else:

            reply = (
                "Your Paper Portfolio Summary\n\n"
                f"Starting Capital: ₹{session['starting_capital']:,.2f}\n"
                f"Available Cash: ₹{session['cash_balance']:,.2f}\n"
                f"Invested Value: ₹{session['invested_value']:,.2f}\n"
                f"Current Holdings Value: ₹{session['current_holdings_value']:,.2f}\n"
                f"Total Portfolio Value: ₹{session['portfolio_value']:,.2f}\n"
                f"Total P&L: ₹{session['total_pnl']:,.2f}\n"
                f"Return: {session['return_percentage']:.2f}%\n"
                f"Number of Holdings: {len(holdings)}"
            )

        return {
            "success": True,
            "reply": reply,
            "portfolio_intent": portfolio_intent
        }
