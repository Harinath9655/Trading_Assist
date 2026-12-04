
from concurrent.futures import ThreadPoolExecutor
import logging

from service.recommendation_service import get_recommendation
from service.news_service import get_news_for_company
from analysis.personalized_score import calculate_personalized_score


logger = logging.getLogger(__name__)


DEFAULT_AI_PREFERENCES = {
    "recommendation_style": "Balanced",
    "technical_analysis": True,
    "news_analysis": True,
    "explanation_level": "Detailed"
}


def generate_personalized_recommendation(
    symbol,
    trading_preference,
    ai_preferences=None
):

    # 1. Validate trading preferences.
    if trading_preference is None:
        return {
            "success": False,
            "message": "Trading preferences are required."
        }

    # 2. Apply AI preference defaults.
    preferences = {
        **DEFAULT_AI_PREFERENCES,
        **(ai_preferences or {})
    }

    # 3. Fetch technical analysis first.
    # News lookup needs the resolved company symbol.
    try:
        stock_report = get_recommendation(symbol)

    except Exception:
        logger.exception("Technical analysis failed for %s", symbol)

        return {
            "success": False,
            "message": "Technical analysis is temporarily unavailable."
        }

    if not stock_report or not stock_report.get("success"):
        return {
            "success": False,
            "message": (
                stock_report.get(
                    "message",
                    "Stock data unavailable."
                )
                if stock_report else "Stock data unavailable."
            )
        }

    # 4. Fetch news in a separate worker.
    news_report = None
    news_status = "DISABLED"

    if preferences["news_analysis"]:

        def fetch_news():
            return get_news_for_company(stock_report["symbol"])

        try:
            with ThreadPoolExecutor(max_workers=1) as executor:

                future = executor.submit(fetch_news)

                news_report = future.result()

            if (
                news_report
                and news_report.get("sentiment") is not None
            ):
                news_status = "AVAILABLE"
            else:
                news_status = "UNAVAILABLE"

        except Exception:
            logger.exception(
                "News analysis failed for %s",
                stock_report["symbol"]
            )

            news_status = "ERROR"

    # 5. Extract news sentiment.
    news_sentiment = (
        news_report.get("sentiment")
        if news_report else None
    )

    # 6. Prepare technical analysis.
    analysis_report = {
        "details": stock_report.get("details", [])
    }

    # 7. Calculate personalized recommendation.
    personalized_report = calculate_personalized_score(
        analysis_report=analysis_report,
        trading_style=trading_preference.trading_style,
        risk_level=trading_preference.risk_level,
        holding_period=trading_preference.holding_period,
        ai_preferences=preferences,
        news_sentiment=news_sentiment
    )

    # 8. Return combined report.
    return {
        "success": True,

        "symbol": stock_report["symbol"],
        "current_price": stock_report["current_price"],

        "recommendation": personalized_report["signal"],
        "score": personalized_report["score"],
        "confidence": personalized_report["confidence"],

        "buy_signals": stock_report.get("buy_signals", 0),
        "sell_signals": stock_report.get("sell_signals", 0),
        "overall_signal": stock_report.get("overall_signal"),

        "details": stock_report.get("details", []),

        "reasons": personalized_report["reasons"],

        "technical_score": personalized_report["technical_score"],
        "news_score": personalized_report["news_score"],

        "analysis_sources": personalized_report["analysis_sources"],

        "news_sentiment": news_sentiment,
        "news_status": news_status,

        "preferences": {
            "trading_style": trading_preference.trading_style,
            "risk_level": trading_preference.risk_level,
            "holding_period": trading_preference.holding_period,
            "investment_amount": trading_preference.investment_amount
        },

        "ai_preferences": preferences
    }
