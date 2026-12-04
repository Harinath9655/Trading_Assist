from fastapi import APIRouter
from pydantic import BaseModel

from service.portfolio_service import add_holding, get_portfolio, delete_holding

router = APIRouter()


class HoldingIn(BaseModel):
    symbol: str
    quantity: float
    buy_price: float


@router.get("/portfolio")
def portfolio():
    return get_portfolio()


@router.post("/portfolio")
def create_holding(holding: HoldingIn):
    return add_holding(holding.symbol, holding.quantity, holding.buy_price)


@router.delete("/portfolio/{holding_id}")
def remove_holding(holding_id: int):
    success = delete_holding(holding_id)
    return {"success": success}
