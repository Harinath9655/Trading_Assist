import numpy as np

from data.fetch_data import fetch_Stock_Data


def predict_trend(symbol, lookback_days=30):
    symbol = symbol.upper().strip()

    if not symbol.endswith(".NS"):
        symbol += ".NS"

    data = fetch_Stock_Data(symbol, period="3mo")

    if data is None or data.empty:
        return {"success": False, "message": "No data found"}

    closes = data["Close"].squeeze().dropna().values[-lookback_days:]

    if len(closes) < 5:
        return {"success": False, "message": "Not enough data for a prediction"}

    x = np.arange(len(closes))
    slope, intercept = np.polyfit(x, closes, 1)

    predicted_next = float(slope * len(closes) + intercept)
    current_price = float(closes[-1])

    # R^2 of the linear fit, used as a rough confidence measure.
    fitted = slope * x + intercept
    ss_res = np.sum((closes - fitted) ** 2)
    ss_tot = np.sum((closes - np.mean(closes)) ** 2)
    r_squared = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0

    if slope > 0:
        direction = "UP"
    elif slope < 0:
        direction = "DOWN"
    else:
        direction = "FLAT"

    return {
        "success": True,
        "symbol": symbol,
        "current_price": round(current_price, 2),
        "predicted_next_close": round(predicted_next, 2),
        "trend_direction": direction,
        "confidence": round(max(0.0, min(r_squared, 1.0)) * 100, 2),
        "lookback_days": int(len(closes))
    }
