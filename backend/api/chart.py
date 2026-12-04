from fastapi import APIRouter
from service.chart_service import get_chart_data

router = APIRouter()


@router.get("/chart/{symbol}")
def chart(symbol: str):
    return get_chart_data(symbol)