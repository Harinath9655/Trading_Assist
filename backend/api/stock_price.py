
from fastapi import APIRouter, Depends, HTTPException

from api.auth_dependency import get_current_user
from database.models import User
from service.stock_price_service import get_stock_price

router = APIRouter()


@router.get("/{symbol}")
def fetch_stock_price(
    symbol: str,
    current_user: User = Depends(get_current_user)
):
    result = get_stock_price(symbol)

    if not result or not result.get("success"):
        raise HTTPException(
            status_code=404,
            detail="Unable to fetch stock price"
        )

    return result
