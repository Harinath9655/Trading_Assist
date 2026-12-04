
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database.models import WatchlistItem, User
from api.auth_dependency import get_db, get_current_user

router = APIRouter()


class WatchlistRequest(BaseModel):
    symbol: str


def normalize_symbol(symbol: str):
    symbol = symbol.strip().upper()

    if not symbol:
        raise HTTPException(
            status_code=400,
            detail="Stock symbol cannot be empty"
        )

    if not symbol.endswith(".NS"):
        symbol += ".NS"

    if not symbol[:-3]:
        raise HTTPException(
            status_code=400,
            detail="Invalid NSE stock symbol"
        )

    if not all(c.isalnum() or c in "&.-" for c in symbol):
        raise HTTPException(
            status_code=400,
            detail="Invalid NSE stock symbol"
        )

    return symbol


# GET: Retrieve the logged-in user's watchlist
@router.get("/")
def get_watchlist(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    items = (
        db.query(WatchlistItem)
        .filter(WatchlistItem.user_id == current_user.id)
        .order_by(WatchlistItem.created_at.desc())
        .all()
    )

    return {
        "success": True,
        "count": len(items),
        "data": [
            {
                "id": item.id,
                "symbol": item.symbol,
                "created_at": item.created_at
            }
            for item in items
        ]
    }


# POST: Add a stock
@router.post("/")
def add_to_watchlist(
    request: WatchlistRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    symbol = normalize_symbol(request.symbol)

    existing = (
        db.query(WatchlistItem)
        .filter(
            WatchlistItem.user_id == current_user.id,
            WatchlistItem.symbol == symbol
        )
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Stock already exists in your watchlist"
        )

    item = WatchlistItem(
        user_id=current_user.id,
        symbol=symbol
    )

    db.add(item)
    db.commit()
    db.refresh(item)

    return {
        "success": True,
        "message": "Stock added to watchlist",
        "data": {
            "id": item.id,
            "symbol": item.symbol
        }
    }


# DELETE: Remove a stock
@router.delete("/{symbol}")
def remove_from_watchlist(
    symbol: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    symbol = normalize_symbol(symbol)

    item = (
        db.query(WatchlistItem)
        .filter(
            WatchlistItem.user_id == current_user.id,
            WatchlistItem.symbol == symbol
        )
        .first()
    )

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Stock not found in your watchlist"
        )

    db.delete(item)
    db.commit()

    return {
        "success": True,
        "message": f"{symbol} removed from watchlist"
    }
