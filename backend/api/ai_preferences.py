
from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database.models import AIPreference
from api.auth_dependency import get_db, get_current_user


router = APIRouter(
    prefix="/ai-preferences",
    tags=["AI Preferences"]
)


class AIPreferenceIn(BaseModel):
    recommendation_style: Literal[
        "Conservative", "Balanced", "Aggressive"
    ] = "Balanced"

    technical_analysis: bool = True
    news_analysis: bool = True

    explanation_level: Literal[
        "Brief", "Detailed", "Advanced"
    ] = "Detailed"


def preference_to_dict(preference):
    return {
        "recommendation_style": preference.recommendation_style,
        "technical_analysis": preference.technical_analysis,
        "news_analysis": preference.news_analysis,
        "explanation_level": preference.explanation_level
    }


@router.get("/")
def get_ai_preferences(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    preference = (
        db.query(AIPreference)
        .filter(AIPreference.user_id == current_user.id)
        .first()
    )

    if not preference:
        return {
            "success": True,
            "data": {
                "recommendation_style": "Balanced",
                "technical_analysis": True,
                "news_analysis": True,
                "explanation_level": "Detailed"
            }
        }

    return {
        "success": True,
        "data": preference_to_dict(preference)
    }


@router.post("/")
@router.put("/")
def save_ai_preferences(
    data: AIPreferenceIn,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    preference = (
        db.query(AIPreference)
        .filter(AIPreference.user_id == current_user.id)
        .first()
    )

    if not preference:
        preference = AIPreference(user_id=current_user.id)
        db.add(preference)

    preference.recommendation_style = data.recommendation_style
    preference.technical_analysis = data.technical_analysis
    preference.news_analysis = data.news_analysis
    preference.explanation_level = data.explanation_level

    db.commit()
    db.refresh(preference)

    return {
        "success": True,
        "message": "AI preferences saved successfully",
        "data": preference_to_dict(preference)
    }
