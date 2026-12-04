
from database.database import SessionLocal
from database.models import (
    PaperTradingSession,
    PaperHolding,
    TradeTransaction
)
from service.stock_price_service import get_stock_price
from database.database import SessionLocal
from database.models import User, PaperTradingSession
from datetime import datetime
from datetime import datetime, timedelta
from database.models import PendingPaperTrade
from concurrent.futures import ThreadPoolExecutor

MIN_CAPITAL = 1000
MAX_CAPITAL = 100000


def normalize_symbol(symbol):
    symbol = symbol.strip().upper()

    if not symbol.endswith(".NS"):
        symbol += ".NS"

    return symbol


def create_paper_session(user_id, starting_capital):
    if not MIN_CAPITAL <= starting_capital <= MAX_CAPITAL:
        return {
            "success": False,
            "message": "Starting capital must be between ₹1,000 and ₹1,00,000"
        }

    db = SessionLocal()

    try:
        session = PaperTradingSession(
            user_id=user_id,
            starting_capital=starting_capital,
            cash_balance=starting_capital,
            status="active"
        )

        db.add(session)
        db.commit()
        db.refresh(session)

        return {
            "success": True,
            "message": "Paper trading session created",
            "session_id": session.id,
            "starting_capital": session.starting_capital,
            "cash_balance": session.cash_balance
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def buy_stock(user_id, session_id, symbol, quantity):
    if quantity <= 0:
        return {"success": False, "message": "Quantity must be greater than zero"}

    symbol = normalize_symbol(symbol)

    price_data = get_stock_price(symbol)

    if not price_data.get("success"):
        return {"success": False, "message": "Unable to fetch stock price"}

    current_price = price_data["current_price"]
    total_amount = round(current_price * quantity, 2)

    db = SessionLocal()

    try:
        session = db.query(PaperTradingSession).filter(
            PaperTradingSession.id == session_id,
            PaperTradingSession.user_id == user_id,
            PaperTradingSession.status == "active"
        ).first()

        if not session:
            return {"success": False, "message": "Active trading session not found"}

        if session.cash_balance < total_amount:
            return {"success": False, "message": "Insufficient virtual balance"}

        holding = db.query(PaperHolding).filter(
            PaperHolding.session_id == session_id,
            PaperHolding.symbol == symbol
        ).first()

        if holding:
            old_quantity = holding.quantity
            new_quantity = old_quantity + quantity

            holding.average_buy_price = (
                (old_quantity * holding.average_buy_price)
                + (quantity * current_price)
            ) / new_quantity

            holding.quantity = new_quantity

        else:
            holding = PaperHolding( 
                session_id=session_id,
                symbol=symbol,
                quantity=quantity,
                average_buy_price=current_price
            )

            db.add(holding)

        session.cash_balance = round(
            session.cash_balance - total_amount, 2
        )

        transaction = TradeTransaction(
            session_id=session_id,
            symbol=symbol,
            transaction_type="BUY",
            quantity=quantity,
            price=current_price,
            total_amount=total_amount,
            realized_pnl=0
        )

        db.add(transaction)
        db.commit()

        return {
            "success": True,
            "message": "Stock purchased successfully",
            "symbol": symbol,
            "quantity": quantity,
            "purchase_price": current_price,
            "total_amount": total_amount,
            "remaining_balance": session.cash_balance
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def sell_stock(user_id, session_id, symbol, quantity):
    if quantity <= 0:
        return {"success": False, "message": "Quantity must be greater than zero"}

    symbol = normalize_symbol(symbol)

    price_data = get_stock_price(symbol)

    if not price_data.get("success"):
        return {"success": False, "message": "Unable to fetch stock price"}

    current_price = price_data["current_price"]

    db = SessionLocal()

    try:
        session = db.query(PaperTradingSession).filter(
            PaperTradingSession.id == session_id,
            PaperTradingSession.user_id == user_id,
            PaperTradingSession.status == "active"
        ).first()

        if not session:
            return {"success": False, "message": "Active trading session not found"}

        holding = db.query(PaperHolding).filter(
            PaperHolding.session_id == session_id,
            PaperHolding.symbol == symbol
        ).first()

        if not holding or holding.quantity < quantity:
            return {
                "success": False,
                "message": "Insufficient stock quantity"
            }

        total_amount = round(current_price * quantity, 2)

        realized_pnl = round(
            (current_price - holding.average_buy_price) * quantity,
            2
        )

        holding.quantity = round(holding.quantity - quantity, 8)

        if holding.quantity <= 0.00000001:
            db.delete(holding)

        session.cash_balance = round(
            session.cash_balance + total_amount, 2
        )

        transaction = TradeTransaction(
            session_id=session_id,
            symbol=symbol,
            transaction_type="SELL",
            quantity=quantity,
            price=current_price,
            total_amount=total_amount,
            realized_pnl=realized_pnl
        )

        db.add(transaction)
        db.commit()

        return {
            "success": True,
            "message": "Stock sold successfully",
            "symbol": symbol,
            "quantity": quantity,
            "sell_price": current_price,
            "total_amount": total_amount,
            "realized_pnl": realized_pnl,
            "remaining_balance": session.cash_balance
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

def get_paper_portfolio(user_id, session_id):

    db = SessionLocal()

    try:
        session = db.query(PaperTradingSession).filter(
            PaperTradingSession.id == session_id,
            PaperTradingSession.user_id == user_id
        ).first()

        if not session:
            return {
                "success": False,
                "message": "Trading session not found"
            }

        holdings = db.query(PaperHolding).filter(
            PaperHolding.session_id == session_id
        ).all()

        # Copy database values before concurrent requests.
        holding_items = [
            {
                "symbol": holding.symbol,
                "quantity": holding.quantity,
                "average_buy_price": holding.average_buy_price
            }
            for holding in holdings
        ]

        cash_balance = round(session.cash_balance, 2)
        starting_capital = session.starting_capital

    finally:
        db.close()

    # Fetch stock prices concurrently.
    def fetch_price(item):
        try:
            return item["symbol"], get_stock_price(item["symbol"])
        except Exception as error:
            print(
                f"Portfolio price error for {item['symbol']}: {error}"
            )
            return item["symbol"], {"success": False}

    with ThreadPoolExecutor(max_workers=5) as executor:
        price_results = dict(
            executor.map(fetch_price, holding_items)
        )

    holdings_data = []
    invested_value = 0.0
    current_value = 0.0

    for holding in holding_items:

        symbol = holding["symbol"]
        quantity = holding["quantity"]
        average_buy_price = holding["average_buy_price"]

        price_data = price_results.get(symbol, {})

        if not price_data.get("success"):

            current_price = None
            stock_value = None
            pnl = None
            pnl_percent = None

        else:

            current_price = price_data["current_price"]

            invested = quantity * average_buy_price
            stock_value = quantity * current_price

            pnl = stock_value - invested

            pnl_percent = (
                (pnl / invested) * 100
                if invested else 0
            )

            invested_value += invested
            current_value += stock_value

        holdings_data.append({
            "symbol": symbol,
            "quantity": quantity,
            "average_buy_price": round(average_buy_price, 2),
            "current_price": current_price,
            "current_value": (
                round(stock_value, 2)
                if stock_value is not None else None
            ),
            "pnl": round(pnl, 2) if pnl is not None else None,
            "pnl_percent": (
                round(pnl_percent, 2)
                if pnl_percent is not None else None
            )
        })

    invested_value = round(invested_value, 2)
    current_value = round(current_value, 2)

    portfolio_value = round(
        cash_balance + current_value, 2
    )

    total_pnl = round(
        portfolio_value - starting_capital, 2
    )

    return {
        "success": True,
        "session": {
            "id": session_id,
            "status": "active",
            "starting_capital": starting_capital,
            "cash_balance": cash_balance,
            "invested_value": invested_value,
            "current_holdings_value": current_value,
            "portfolio_value": portfolio_value,
            "total_pnl": total_pnl,
            "return_percentage": round(
                (total_pnl / starting_capital) * 100,
                2
            ) if starting_capital else 0
        },
        "holdings": holdings_data
    }

def get_transaction_history(user_id, session_id):
    db = SessionLocal()

    try:
        session = db.query(PaperTradingSession).filter(
            PaperTradingSession.id == session_id,
            PaperTradingSession.user_id == user_id
        ).first()

        if not session:
            return {
                "success": False,
                "message": "Trading session not found"
            }

        transactions = db.query(TradeTransaction).filter(
            TradeTransaction.session_id == session_id
        ).order_by(
            TradeTransaction.executed_at.desc(),
            TradeTransaction.id.desc()
        ).all()

        history = []

        for trade in transactions:
            history.append({
                "id": trade.id,
                "symbol": trade.symbol,
                "transaction_type": trade.transaction_type,
                "quantity": trade.quantity,
                "price": round(trade.price, 2),
                "total_amount": round(trade.total_amount, 2),
                "realized_pnl": round(trade.realized_pnl or 0, 2),
                "executed_at": (
                    trade.executed_at.isoformat()
                    if trade.executed_at else None
                )
            })

        return {
            "success": True,
            "session_id": session_id,
            "total_transactions": len(history),
            "transactions": history
        }

    finally:
        db.close()

from datetime import datetime, date, time

from database.models import PortfolioSnapshot


def save_portfolio_snapshot(user_id, session_id):
    # Get the latest portfolio valuation
    portfolio = get_paper_portfolio(user_id, session_id)

    if not portfolio["success"]:
        return portfolio

    session_data = portfolio["session"]

    db = SessionLocal()

    try:
        today = date.today()
        snapshot_date = datetime.combine(today, time.min)

        existing = db.query(PortfolioSnapshot).filter(
            PortfolioSnapshot.session_id == session_id,
            PortfolioSnapshot.snapshot_date == snapshot_date
        ).first()

        if existing:
            existing.cash_balance = session_data["cash_balance"]
            existing.invested_value = session_data["current_holdings_value"]
            existing.portfolio_value = session_data["portfolio_value"]
            existing.total_pnl = session_data["total_pnl"]
            existing.return_percentage = session_data["return_percentage"]

            message = "Today's portfolio snapshot updated"

        else:
            snapshot = PortfolioSnapshot(
                session_id=session_id,
                snapshot_date=snapshot_date,
                cash_balance=session_data["cash_balance"],
                invested_value=session_data["current_holdings_value"],
                portfolio_value=session_data["portfolio_value"],
                total_pnl=session_data["total_pnl"],
                return_percentage=session_data["return_percentage"]
            )

            db.add(snapshot)
            message = "Portfolio snapshot saved"

        db.commit()

        return {
            "success": True,
            "message": message,
            "session_id": session_id,
            "portfolio_value": session_data["portfolio_value"],
            "total_pnl": session_data["total_pnl"],
            "return_percentage": session_data["return_percentage"]
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

def get_performance_history(user_id, session_id):
    db = SessionLocal()

    try:
        session = db.query(PaperTradingSession).filter(
            PaperTradingSession.id == session_id,
            PaperTradingSession.user_id == user_id
        ).first()

        if not session:
            return {
                "success": False,
                "message": "Trading session not found"
            }

        snapshots = db.query(PortfolioSnapshot).filter(
            PortfolioSnapshot.session_id == session_id
        ).order_by(
            PortfolioSnapshot.snapshot_date.asc()
        ).all()

        history = []

        for snapshot in snapshots:
            history.append({
                "date": snapshot.snapshot_date.strftime("%Y-%m-%d"),
                "cash_balance": round(snapshot.cash_balance, 2),
                "invested_value": round(snapshot.invested_value, 2),
                "portfolio_value": round(snapshot.portfolio_value, 2),
                "total_pnl": round(snapshot.total_pnl, 2),
                "return_percentage": round(
                    snapshot.return_percentage, 2
                )
            })

        return {
            "success": True,
            "session_id": session_id,
            "total_snapshots": len(history),
            "starting_capital": session.starting_capital,
            "history": history
        }

    finally:
        db.close()

def get_trading_statistics(user_id, session_id):
    db = SessionLocal()

    try:
        session = db.query(PaperTradingSession).filter(
            PaperTradingSession.id == session_id,
            PaperTradingSession.user_id == user_id
        ).first()

        if not session:
            return {
                "success": False,
                "message": "Trading session not found"
            }

        trades = db.query(TradeTransaction).filter(
            TradeTransaction.session_id == session_id,
            TradeTransaction.transaction_type == "SELL"
        ).all()

        total_trades = len(trades)

        winning_trades = sum(
            1 for trade in trades
            if (trade.realized_pnl or 0) > 0
        )

        losing_trades = sum(
            1 for trade in trades
            if (trade.realized_pnl or 0) < 0
        )

        breakeven_trades = total_trades - winning_trades - losing_trades

        total_realized_pnl = sum(
            trade.realized_pnl or 0 for trade in trades
        )

        win_rate = (
            winning_trades / total_trades * 100
            if total_trades else 0
        )

        average_pnl = (
            total_realized_pnl / total_trades
            if total_trades else 0
        )

        pnl_values = [
            trade.realized_pnl or 0 for trade in trades
        ]

        return {
            "success": True,
            "session_id": session_id,
            "statistics": {
                "total_completed_trades": total_trades,
                "winning_trades": winning_trades,
                "losing_trades": losing_trades,
                "breakeven_trades": breakeven_trades,
                "win_rate": round(win_rate, 2),
                "total_realized_pnl": round(total_realized_pnl, 2),
                "average_pnl_per_trade": round(average_pnl, 2),
                "best_trade": round(max(pnl_values), 2) if pnl_values else 0,
                "worst_trade": round(min(pnl_values), 2) if pnl_values else 0
            }
        }

    finally:
        db.close()
def get_user_sessions(user_id: int):
    db = SessionLocal()

    try:
        sessions = (
            db.query(PaperTradingSession)
            .filter(PaperTradingSession.user_id == user_id)
            .order_by(PaperTradingSession.created_at.desc())
            .all()
        )

        return {
            "success": True,
            "sessions": [
                {
                    "session_id": session.id,
                    "starting_capital": session.starting_capital,
                    "cash_balance": session.cash_balance,
                    "status": session.status,
                    "created_at": session.created_at,
                    "closed_at": session.closed_at
                }
                for session in sessions
            ]
        }

    finally:
        db.close()

def close_paper_session(user_id: int, session_id: int):
    db = SessionLocal()

    try:
        session = db.query(PaperTradingSession).filter(
            PaperTradingSession.id == session_id,
            PaperTradingSession.user_id == user_id
        ).first()

        if not session:
            return {
                "success": False,
                "message": "Trading session not found"
            }

        if session.status == "closed":
            return {
                "success": False,
                "message": "Session is already closed"
            }

        user = db.query(User).filter(
            User.id == user_id
        ).first()

        session.status = "closed"
        session.closed_at = datetime.utcnow()

        # Clear the active session if this is the selected session
        if user and user.active_session_id == session.id:
            user.active_session_id = None

        db.commit()

        return {
            "success": True,
            "message": "Paper trading session closed successfully",
            "session_id": session.id,
            "status": session.status,
            "closed_at": session.closed_at
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

def set_active_paper_session(user_id, session_id):
    """
    Select a paper-trading session for the user.
    Only sessions owned by the user and currently active can be selected.
    """

    db = SessionLocal()

    try:
        user = db.query(User).filter(
            User.id == user_id
        ).first()

        if not user:
            return {
                "success": False,
                "message": "User not found."
            }

        session = db.query(PaperTradingSession).filter(
            PaperTradingSession.id == session_id,
            PaperTradingSession.user_id == user_id
        ).first()

        if not session:
            return {
                "success": False,
                "message": "Paper trading session not found."
            }

        if session.status != "active":
            return {
                "success": False,
                "message": "This paper trading session is closed."
            }

        user.active_session_id = session.id

        db.commit()

        return {
            "success": True,
            "message": "Active paper trading session updated.",
            "active_session_id": session.id
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def get_active_paper_session(user_id):
    """
    Retrieve the currently selected active paper-trading session.
    """

    db = SessionLocal()

    try:
        user = db.query(User).filter(
            User.id == user_id
        ).first()

        if not user or not user.active_session_id:
            return None

        session = db.query(PaperTradingSession).filter(
            PaperTradingSession.id == user.active_session_id,
            PaperTradingSession.user_id == user_id,
            PaperTradingSession.status == "active"
        ).first()

        if not session:
            user.active_session_id = None
            db.commit()
            return None

        return {
            "session_id": session.id,
            "starting_capital": session.starting_capital,
            "cash_balance": session.cash_balance,
            "status": session.status
        }

    finally:
        db.close()

def create_pending_paper_trade(user_id, symbol, transaction_type, quantity):
    """
    Create a trade request that requires user confirmation.
    """

    db = SessionLocal()

    try:
        user = db.query(User).filter(
            User.id == user_id
        ).first()

        if not user or not user.active_session_id:
            return {
                "success": False,
                "message": "Please select an active paper trading session first."
            }

        session = db.query(PaperTradingSession).filter(
            PaperTradingSession.id == user.active_session_id,
            PaperTradingSession.user_id == user_id,
            PaperTradingSession.status == "active"
        ).first()

        if not session:
            return {
                "success": False,
                "message": "No valid active paper trading session found."
            }

        if not isinstance(quantity, (int, float)) or quantity <= 0:
            return {
                "success": False,
                "message": "Quantity must be greater than zero."
            }

        transaction_type = transaction_type.upper()

        if transaction_type not in ["BUY", "SELL"]:
            return {
                "success": False,
                "message": "Invalid transaction type."
            }

        normalized_symbol = normalize_symbol(symbol)

        pending_trade = PendingPaperTrade(
            user_id=user_id,
            session_id=session.id,
            symbol=normalized_symbol,
            transaction_type=transaction_type,
            quantity=quantity,
            status="pending",
            expires_at=datetime.utcnow() + timedelta(minutes=5)
        )

        db.add(pending_trade)
        db.commit()
        db.refresh(pending_trade)

        return {
            "success": True,
            "message": "Trade confirmation required.",
            "confirmation_id": pending_trade.id,
            "symbol": normalized_symbol,
            "transaction_type": transaction_type,
            "quantity": quantity,
            "session_id": session.id,
            "expires_at": pending_trade.expires_at.isoformat()
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def cancel_pending_paper_trade(user_id, confirmation_id):
    """
    Cancel a pending trade request.
    """

    db = SessionLocal()

    try:
        pending_trade = db.query(PendingPaperTrade).filter(
            PendingPaperTrade.id == confirmation_id,
            PendingPaperTrade.user_id == user_id,
            PendingPaperTrade.status == "pending"
        ).first()

        if not pending_trade:
            return {
                "success": False,
                "message": "Pending trade not found or already processed."
            }

        if pending_trade.expires_at <= datetime.utcnow():
            pending_trade.status = "expired"
            db.commit()

            return {
                "success": False,
                "message": "Trade confirmation has expired."
            }

        pending_trade.status = "cancelled"
        db.commit()

        return {
            "success": True,
            "message": "Pending trade cancelled."
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

def confirm_pending_paper_trade(user_id, confirmation_id):
    """
    Confirm and execute a pending paper trade exactly once.
    """

    db = SessionLocal()

    try:
        # Find the user's pending trade
        pending = db.query(PendingPaperTrade).filter(
            PendingPaperTrade.id == confirmation_id,
            PendingPaperTrade.user_id == user_id
        ).first()

        if not pending:
            return {
                "success": False,
                "message": "Trade confirmation not found."
            }

        if pending.status != "pending":
            return {
                "success": False,
                "message": f"Trade already processed. Status: {pending.status}"
            }

        if pending.expires_at <= datetime.utcnow():
            pending.status = "expired"
            db.commit()

            return {
                "success": False,
                "message": "Trade confirmation expired. Please create a new request."
            }

        # Verify the user and selected session
        user = db.query(User).filter(
            User.id == user_id
        ).first()

        session = db.query(PaperTradingSession).filter(
            PaperTradingSession.id == pending.session_id,
            PaperTradingSession.user_id == user_id,
            PaperTradingSession.status == "active"
        ).first()

        if not user or not session:
            return {
                "success": False,
                "message": "The paper trading session is no longer active."
            }

        if user.active_session_id != pending.session_id:
            return {
                "success": False,
                "message": "Your active trading session has changed. Select the original session to continue."
            }

        # Atomically claim the pending request.
        # Only one confirmation request can change pending -> executing.
        claimed = db.query(PendingPaperTrade).filter(
            PendingPaperTrade.id == confirmation_id,
            PendingPaperTrade.user_id == user_id,
            PendingPaperTrade.status == "pending",
            PendingPaperTrade.expires_at > datetime.utcnow()
        ).update(
            {"status": "executing"},
            synchronize_session=False
        )

        db.commit()

        if claimed != 1:
            return {
                "success": False,
                "message": "This trade has already been confirmed or expired."
            }

        # Save values before closing this database session
        session_id = pending.session_id
        symbol = pending.symbol
        transaction_type = pending.transaction_type
        quantity = pending.quantity

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

    # Execute using the existing trading engine
    try:
        if transaction_type == "BUY":
            result = buy_stock(
                user_id,
                session_id,
                symbol,
                quantity
            )

        elif transaction_type == "SELL":
            result = sell_stock(
                user_id,
                session_id,
                symbol,
                quantity
            )

        else:
            result = {
                "success": False,
                "message": "Invalid transaction type."
            }

        update_db = SessionLocal()

        try:
            trade = update_db.query(PendingPaperTrade).filter(
                PendingPaperTrade.id == confirmation_id,
                PendingPaperTrade.user_id == user_id,
                PendingPaperTrade.status == "executing"
            ).first()

            if trade:
                trade.status = (
                    "executed" if result.get("success") else "failed"
                )

                if result.get("success"):
                    trade.executed_at = datetime.utcnow()

                update_db.commit()

        finally:
            update_db.close()

        return result

    except Exception:
        update_db = SessionLocal()

        try:
            trade = update_db.query(PendingPaperTrade).filter(
                PendingPaperTrade.id == confirmation_id,
                PendingPaperTrade.status == "executing"
            ).first()

            if trade:
                trade.status = "failed"
                update_db.commit()

        finally:
            update_db.close()

        raise
