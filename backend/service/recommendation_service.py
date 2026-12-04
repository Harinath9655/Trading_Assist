
import time
import logging
from threading import Lock

from data.fetch_data import fetch_Stock_Data
from indicators.indicators import calculate_all_indicators
from analysis.analyzer import analyse_all_indicators
from analysis.Score import calculate_score
from analysis.recommendation import generate_recommendation


logger = logging.getLogger(__name__)

RECOMMENDATION_CACHE = {}
CACHE_DURATION = 10
cache_lock = Lock()


def get_recommendation(symbol: str):

    if not isinstance(symbol, str) or not symbol.strip():
        return {
            "success": False,
            "message": "Invalid stock symbol."
        }

    symbol = symbol.strip().upper()

    if not symbol.endswith(".NS"):
        symbol += ".NS"

    # 1. Check cache.
    current_time = time.monotonic()

    with cache_lock:

        cached = RECOMMENDATION_CACHE.get(symbol)

        if cached:

            cached_report, cached_time = cached

            if current_time - cached_time < CACHE_DURATION:
                return cached_report.copy()

            del RECOMMENDATION_CACHE[symbol]

    # 2. Fetch stock data.
    try:

        data = fetch_Stock_Data(symbol)

        if data is None or data.empty:
            return {
                "success": False,
                "message": "No data found"
            }

        # 3. Calculate indicators.
        calculate_all_indicators(data)

        # 4. Analyze indicators.
        analysis_report = analyse_all_indicators(data)

        # 5. Calculate score.
        score_report = calculate_score(analysis_report)

        # 6. Generate recommendation.
        recommendation_report = generate_recommendation(
            score_report
        )

        current_price = float(
            data["Close"].iloc[-1]
        )

        result = {
            "success": True,
            "symbol": symbol,
            "current_price": round(current_price, 2),

            "recommendation": recommendation_report["recommendation"],
            "score": recommendation_report["score"],
            "confidence": recommendation_report["confidence"],

            "buy_signals": analysis_report["buy_signals"],
            "sell_signals": analysis_report["sell_signals"],
            "overall_signal": analysis_report["overall_signal"],

            "details": analysis_report["details"]
        }

        # 7. Save successful result in cache.
        with cache_lock:
            RECOMMENDATION_CACHE[symbol] = (
                result.copy(),
                time.monotonic()
            )

        return result

    except Exception:

        logger.exception(
            "Recommendation generation failed for %s",
            symbol
        )

        return {
            "success": False,
            "message": "Unable to generate stock recommendation."
        }
