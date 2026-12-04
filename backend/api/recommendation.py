
import re

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from api.auth_dependency import get_db, get_current_user
from database.models import TradingPreference, AIPreference, User

from service.personalized_recommendation_service import (
    generate_personalized_recommendation
)


router = APIRouter()


@router.get("/recommendation/{symbol}")
def get_personalized_recommendation(

    symbol: str,

    current_user: User = Depends(get_current_user),

    db: Session = Depends(get_db)

):

    # 1. Validate stock symbol
    symbol = symbol.strip().upper()

    if not re.fullmatch(r"[A-Z0-9&._-]{1,30}", symbol):
        raise HTTPException(
            status_code=400,
            detail="Invalid stock symbol."
        )

    # 2. Retrieve trading preferences
    trading_preference = (
        db.query(TradingPreference)
        .filter(
            TradingPreference.user_id == current_user.id
        )
        .first()
    )

    if not trading_preference:

        raise HTTPException(
            status_code=404,
            detail="Please save your trading preferences first."
        )

    # 3. Retrieve AI preferences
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

    # 4. Generate personalized recommendation
    try:

        report = generate_personalized_recommendation(
            symbol=symbol,
            trading_preference=trading_preference,
            ai_preferences=ai_preferences
        )

        if not report or not report.get("success"):

            raise HTTPException(
                status_code=404,
                detail=(
                    report.get("message", "Recommendation unavailable.")
                    if report else "Recommendation unavailable."
                )
            )

        return report

    except HTTPException:
        raise

    except Exception as error:

        print("Recommendation API error:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to generate recommendation right now."
        )
