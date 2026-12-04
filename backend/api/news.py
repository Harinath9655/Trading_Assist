from fastapi import APIRouter
from service.news_service import get_news_for_company

router = APIRouter()


@router.get("/news/{company_name}")
def news(company_name: str):
    return get_news_for_company(company_name)
