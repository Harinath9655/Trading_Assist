
import yfinance as yf

from indicators.indicators import calculate_all_indicators


def get_chart_data(symbol: str):

    try:
        symbol = symbol.strip().upper()

        if not symbol:
            return {
                "success": False,
                "message": "Stock symbol is required"
            }

        stock = yf.Ticker(symbol)

        data = stock.history(
            period="3mo",
            interval="1d",
            auto_adjust=True
        )

        if data is None or data.empty:
            return {
                "success": False,
                "message": f"No chart data found for {symbol}"
            }

        required_columns = [
            "Open",
            "High",
            "Low",
            "Close",
            "Volume"
        ]

        missing_columns = [
            column for column in required_columns
            if column not in data.columns
        ]

        if missing_columns:
            return {
                "success": False,
                "message": "Required market data is missing"
            }

        data = calculate_all_indicators(data)

        return {
            "success": True,
            "symbol": symbol,

            "dates": data.index.strftime("%Y-%m-%d").tolist(),

            "close": data["Close"].round(2).fillna(0).tolist(),

            "sma20": data["SMA20"].round(2).fillna(0).tolist(),

            "sma50": data["SMA50"].round(2).fillna(0).tolist(),

            "rsi": data["RSI"].round(2).fillna(0).tolist(),

            "ema20": data["EMA20"].round(2).fillna(0).tolist(),

            "ema50": data["EMA50"].round(2).fillna(0).tolist()
        }

    except Exception as error:

        print(f"Chart service error: {error}")

        return {
            "success": False,
            "message": "Unable to generate stock chart data"
        }
