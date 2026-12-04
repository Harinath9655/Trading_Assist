
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from database.models import User
from api.auth_dependency import get_current_user

from service.paper_trading_service import (
    create_paper_session,
    buy_stock,
    sell_stock,
    get_paper_portfolio,
    get_transaction_history,
    save_portfolio_snapshot,
    get_performance_history,
    get_trading_statistics,
    get_user_sessions,
    close_paper_session,
    set_active_paper_session,
)

router = APIRouter()


# =====================================
# REQUEST MODELS
# =====================================

class CreateSessionRequest(BaseModel):
    starting_capital: float = Field(
        ge=1000,
        le=100000
    )


class TradeRequest(BaseModel):
    symbol: str = Field(
        min_length=1,
        max_length=30
    )

    quantity: float = Field(
        gt=0
    )


# =====================================
# CREATE PAPER TRADING SESSION
# =====================================

@router.post("/sessions")
def create_session(
    request: CreateSessionRequest,
    current_user: User = Depends(get_current_user)
):
    result = create_paper_session(
        current_user.id,
        request.starting_capital
    )

    if not result.get("success"):
        raise HTTPException(
            status_code=400,
            detail=result.get("message")
        )

    return result


# =====================================
# GET ALL USER SESSIONS
# =====================================

@router.get("/sessions")
def list_sessions(
    current_user: User = Depends(get_current_user)
):
    return get_user_sessions(current_user.id)


# =====================================
# ACTIVATE PAPER TRADING SESSION
# =====================================

@router.post("/sessions/{session_id}/activate")
def activate_paper_session(
    session_id: int,
    current_user: User = Depends(get_current_user)
):
    result = set_active_paper_session(
        user_id=current_user.id,
        session_id=session_id
    )

    if not result.get("success"):
        raise HTTPException(
            status_code=400,
            detail=result.get("message")
        )

    return result


# =====================================
# BUY STOCK
# =====================================

@router.post("/sessions/{session_id}/buy")
def buy(
    session_id: int,
    request: TradeRequest,
    current_user: User = Depends(get_current_user)
):
    result = buy_stock(
        current_user.id,
        session_id,
        request.symbol,
        request.quantity
    )

    if not result.get("success"):
        raise HTTPException(
            status_code=400,
            detail=result.get("message")
        )

    return result


# =====================================
# SELL STOCK
# =====================================

@router.post("/sessions/{session_id}/sell")
def sell(
    session_id: int,
    request: TradeRequest,
    current_user: User = Depends(get_current_user)
):
    result = sell_stock(
        current_user.id,
        session_id,
        request.symbol,
        request.quantity
    )

    if not result.get("success"):
        raise HTTPException(
            status_code=400,
            detail=result.get("message")
        )

    return result


# =====================================
# GET PAPER PORTFOLIO
# =====================================

@router.get("/sessions/{session_id}/portfolio")
def view_portfolio(
    session_id: int,
    current_user: User = Depends(get_current_user)
):
    result = get_paper_portfolio(
        current_user.id,
        session_id
    )

    if not result.get("success"):
        raise HTTPException(
            status_code=404,
            detail=result.get("message")
        )

    return result


# =====================================
# GET TRANSACTION HISTORY
# =====================================

@router.get("/sessions/{session_id}/transactions")
def transaction_history(
    session_id: int,
    current_user: User = Depends(get_current_user)
):
    result = get_transaction_history(
        current_user.id,
        session_id
    )

    if not result.get("success"):
        raise HTTPException(
            status_code=404,
            detail=result.get("message")
        )

    return result


# =====================================
# SAVE PORTFOLIO SNAPSHOT
# =====================================

@router.post("/sessions/{session_id}/snapshot")
def create_snapshot(
    session_id: int,
    current_user: User = Depends(get_current_user)
):
    result = save_portfolio_snapshot(
        current_user.id,
        session_id
    )

    if not result.get("success"):
        raise HTTPException(
            status_code=400,
            detail=result.get("message")
        )

    return result


# =====================================
# GET PERFORMANCE HISTORY
# =====================================

@router.get("/sessions/{session_id}/performance")
def performance_history(
    session_id: int,
    current_user: User = Depends(get_current_user)
):
    result = get_performance_history(
        current_user.id,
        session_id
    )

    if not result.get("success"):
        raise HTTPException(
            status_code=404,
            detail=result.get("message")
        )

    return result


# =====================================
# GET TRADING STATISTICS
# =====================================

@router.get("/sessions/{session_id}/statistics")
def trading_statistics(
    session_id: int,
    current_user: User = Depends(get_current_user)
):
    result = get_trading_statistics(
        current_user.id,
        session_id
    )

    if not result.get("success"):
        raise HTTPException(
            status_code=404,
            detail=result.get("message")
        )

    return result


# =====================================
# CLOSE PAPER TRADING SESSION
# =====================================

@router.post("/sessions/{session_id}/close")
def close_session(
    session_id: int,
    current_user: User = Depends(get_current_user)
):
    result = close_paper_session(
        current_user.id,
        session_id
    )

    if not result.get("success"):
        raise HTTPException(
            status_code=400,
            detail=result.get("message")
        )

    return result
