from fastapi import APIRouter

from service.market_service import get_market_indices


router = APIRouter()


@router.get("/market")
def market():

    return get_market_indices()