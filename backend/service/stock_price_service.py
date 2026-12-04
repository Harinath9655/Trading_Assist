
import time
from threading import Lock

from data.fetch_data import fetch_Stock_Data


# Cache successful stock-price responses for 5 seconds.
PRICE_CACHE = {}
CACHE_DURATION = 5

cache_lock = Lock()


def normalize_symbol(symbol: str):
    symbol = symbol.strip().upper()

    if not symbol.endswith(".NS"):
        symbol += ".NS"

    return symbol


def get_stock_price(symbol: str):

    if not isinstance(symbol, str) or not symbol.strip():
        return {
            "success": False,
            "message": "Invalid stock symbol"
        }

    symbol = normalize_symbol(symbol)

    current_time = time.monotonic()

    # 1. Check cache first
    with cache_lock:
        cached = PRICE_CACHE.get(symbol)

        if cached:
            cached_data, cached_time = cached

            if current_time - cached_time < CACHE_DURATION:
                return cached_data.copy()

            del PRICE_CACHE[symbol]

    # 2. Fetch fresh data if cache misses
    try:
        data = fetch_Stock_Data(symbol, period="5d")

        if data is None or len(data) < 2:
            return {
                "success": False,
                "message": "Stock price data unavailable"
            }

        latest_close = float(data["Close"].iloc[-1])
        previous_close = float(data["Close"].iloc[-2])

        if latest_close <= 0:
            return {
                "success": False,
                "message": "Invalid stock price data"
            }

        change = latest_close - previous_close

        change_percent = (
            (change / previous_close) * 100
            if previous_close else 0
        )

        result = {
            "success": True,
            "symbol": symbol,
            "current_price": round(latest_close, 2),
            "previous_close": round(previous_close, 2),
            "change": round(change, 2),
            "change_percent": round(change_percent, 2)
        }

        # 3. Save successful response in cache
        with cache_lock:
            PRICE_CACHE[symbol] = (result.copy(), time.monotonic())

        return result

    except Exception as error:
        print(f"Stock price error for {symbol}: {error}")

        return {
            "success": False,
            "message": "Unable to fetch stock price"
        }
