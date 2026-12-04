def analyse_rsi(data):
    rsi = data["RSI"].iloc[-1]

    if rsi < 30:
        return {
            "indicator": "RSI",
            "signal": "BUY",
            "reason": f"RSI {rsi:.2f} indicates oversold conditions"
        }

    if rsi > 70:
        return {
            "indicator": "RSI",
            "signal": "SELL",
            "reason": f"RSI {rsi:.2f} indicates overbought conditions"
        }

    return {
        "indicator": "RSI",
        "signal": "NEUTRAL",
        "reason": f"RSI {rsi:.2f} is neutral"
    }


def analyse_ema(data):
    ema20 = data["EMA20"].iloc[-1]
    ema50 = data["EMA50"].iloc[-1]

    if ema20 > ema50:
        return {
            "indicator": "EMA",
            "signal": "BUY",
            "reason": "EMA20 is above EMA50 (Bullish Trend)"
        }

    if ema20 < ema50:
        return {
            "indicator": "EMA",
            "signal": "SELL",
            "reason": "EMA20 is below EMA50 (Bearish Trend)"
        }

    return {
        "indicator": "EMA",
        "signal": "NEUTRAL",
        "reason": "EMA crossover not present"
    }


def analyse_sma(data):
    sma20 = data["SMA20"].iloc[-1]
    sma50 = data["SMA50"].iloc[-1]

    if sma20 > sma50:
        return {
            "indicator": "SMA",
            "signal": "BUY",
            "reason": "SMA20 is above SMA50"
        }

    if sma20 < sma50:
        return {
            "indicator": "SMA",
            "signal": "SELL",
            "reason": "SMA20 is below SMA50"
        }

    return {
        "indicator": "SMA",
        "signal": "NEUTRAL",
        "reason": "SMA crossover not present"
    }


def analyse_macd(data):
    macd = data["MACD"].iloc[-1]
    signal = data["MACD_SIGNAL"].iloc[-1]

    if macd > signal:
        return {
            "indicator": "MACD",
            "signal": "BUY",
            "reason": "MACD is above Signal Line"
        }

    if macd < signal:
        return {
            "indicator": "MACD",
            "signal": "SELL",
            "reason": "MACD is below Signal Line"
        }

    return {
        "indicator": "MACD",
        "signal": "NEUTRAL",
        "reason": "MACD crossover not present"
    }


def analyse_bollinger(data):
    close = data["Close"].squeeze().iloc[-1]
    upper = data["BB_UPPER"].iloc[-1]
    lower = data["BB_LOWER"].iloc[-1]

    if close < lower:
        return {
            "indicator": "BOLLINGER",
            "signal": "BUY",
            "reason": "Price is below lower Bollinger Band"
        }

    if close > upper:
        return {
            "indicator": "BOLLINGER",
            "signal": "SELL",
            "reason": "Price is above upper Bollinger Band"
        }

    return {
        "indicator": "BOLLINGER",
        "signal": "NEUTRAL",
        "reason": "Price is within Bollinger Bands"
    }


def analyse_atr(data):
    atr = data["ATR"].iloc[-1]

    return {
        "indicator": "ATR",
        "signal": "INFO",
        "reason": f"Current ATR: {atr:.2f}"
    }


def analyse_adx(data):
    adx = data["ADX"].iloc[-1]
    plus_di = data["+DI"].iloc[-1]
    minus_di = data["-DI"].iloc[-1]

    if adx < 20:
        return {
            "indicator": "ADX",
            "signal": "NEUTRAL",
            "reason": f"Weak trend (ADX {adx:.2f})"
        }

    if plus_di > minus_di:
        return {
            "indicator": "ADX",
            "signal": "BUY",
            "reason": f"Strong bullish trend (ADX {adx:.2f})"
        }

    return {
        "indicator": "ADX",
        "signal": "SELL",
        "reason": f"Strong bearish trend (ADX {adx:.2f})"
    }


def analyse_volume(data):
    ratio = data["VOLUME_RATIO"].iloc[-1]

    if ratio > 1.5:
        return {
            "indicator": "VOLUME",
            "signal": "BUY",
            "reason": f"Volume is {ratio:.2f}x above average"
        }

    return {
        "indicator": "VOLUME",
        "signal": "NEUTRAL",
        "reason": f"Volume is {ratio:.2f}x average"
    }


def analyse_all_indicators(data):

    results = [
        analyse_rsi(data),
        analyse_ema(data),
        analyse_sma(data),
        analyse_macd(data),
        analyse_bollinger(data),
        analyse_atr(data),
        analyse_adx(data),
        analyse_volume(data)
    ]

    buy_count = 0
    sell_count = 0

    print("\n===== TECHNICAL ANALYSIS REPORT =====\n")

    for result in results:

        print(
            f"{result['indicator']}: "
            f"{result['signal']} -> "
            f"{result['reason']}"
        )

        if result["signal"] == "BUY":
            buy_count += 1

        elif result["signal"] == "SELL":
            sell_count += 1

    print("\n====================================")

    if buy_count >= 5:
        overall_signal = "STRONG BUY"

    elif buy_count > sell_count:
        overall_signal = "BUY"

    elif sell_count >= 5:
        overall_signal = "STRONG SELL"

    elif sell_count > buy_count:
        overall_signal = "SELL"

    else:
        overall_signal = "HOLD"

    total_signals = buy_count + sell_count

    if total_signals > 0:
        confidence = round(
            (max(buy_count, sell_count) / total_signals) * 100,
            2
        )
    else:
        confidence = 50

    print(f"\nOVERALL SIGNAL : {overall_signal}")
    print(f"CONFIDENCE     : {confidence}%")

    return {
        "overall_signal": overall_signal,
        "confidence": confidence,
        "buy_signals": buy_count,
        "sell_signals": sell_count,
        "details": results
    }
