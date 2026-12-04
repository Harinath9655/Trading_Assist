
import json

from typing import List, Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from database.models import TradingPreference, User
from api.auth_dependency import get_db, get_current_user


router = APIRouter(
    prefix="/trading-preferences",
    tags=["Trading Preferences"]
)


class TradingPreferenceIn(BaseModel):
    trading_style: str
    risk_level: str
    investment_amount: float = Field(gt=0)
    holding_period: Optional[str] = None
    preferred_sectors: List[str] = []


def get_holding_period(trading_style: str) -> str:
    style = trading_style.lower()

    if "intraday" in style:
        return "Same Day"
    elif "swing" in style:
        return "Few Days to Weeks"
    elif "long" in style:
        return "Months to Years"

    return "Not Specified"


def preference_to_dict(preference):
    try:
        sectors = json.loads(preference.preferred_sectors or "[]")
    except (json.JSONDecodeError, TypeError):
        sectors = []

    return {
        "id": preference.id,
        "trading_style": preference.trading_style,
        "risk_level": preference.risk_level,
        "investment_amount": preference.investment_amount,
        "holding_period": preference.holding_period,
        "preferred_sectors": sectors
    }


def save_or_update_preferences(data, current_user, db):
    preference = (
        db.query(TradingPreference)
        .filter(TradingPreference.user_id == current_user.id)
        .first()
    )

    holding_period = (
        data.holding_period
        or get_holding_period(data.trading_style)
    )

    if preference:
        preference.trading_style = data.trading_style
        preference.risk_level = data.risk_level
        preference.investment_amount = data.investment_amount
        preference.holding_period = holding_period
        preference.preferred_sectors = json.dumps(
            data.preferred_sectors
        )
        message = "Trading preferences updated"

    else:
        preference = TradingPreference(
            user_id=current_user.id,
            trading_style=data.trading_style,
            risk_level=data.risk_level,
            investment_amount=data.investment_amount,
            holding_period=holding_period,
            preferred_sectors=json.dumps(data.preferred_sectors)
        )

        db.add(preference)
        message = "Trading preferences saved"

    db.commit()
    db.refresh(preference)

    return {
        "success": True,
        "message": message,
        "data": preference_to_dict(preference)
    }


@router.post("/")
def save_trading_preferences(
    data: TradingPreferenceIn,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_or_update_preferences(data, current_user, db)


@router.put("/")
def update_trading_preferences(
    data: TradingPreferenceIn,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_or_update_preferences(data, current_user, db)


@router.get("/")
def get_my_trading_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    preference = (
        db.query(TradingPreference)
        .filter(TradingPreference.user_id == current_user.id)
        .first()
    )

    if not preference:
        return {
            "success": False,
            "message": "No trading preferences found",
            "data": None
        }

    return {
        "success": True,
        "data": preference_to_dict(preference)
    }
