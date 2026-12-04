
def calculate_score(analysis_report):

    score = 0
    total_weight = 0
    reasons = []

    weights = {
        "RSI": 15,
        "EMA": 20,
        "SMA": 15,
        "MACD": 20,
        "BOLLINGER": 10,
        "ADX": 15,
        "VOLUME": 5
    }

    for result in analysis_report["details"]:

        indicator = result["indicator"]
        signal = result["signal"]
        reason = result["reason"]

        if indicator not in weights:
            continue

        weight = weights[indicator]

        if signal not in ("BUY", "SELL", "HOLD", "NEUTRAL"):
            continue

        # Include neutral indicators in the denominator.
        total_weight += weight

        if signal == "BUY":
            score += weight

        elif signal == "SELL":
            score -= weight

        reasons.append(f"{indicator}: {reason}")

    # Normalize score to a percentage.
    normalized_score = (
        (score / total_weight) * 100
        if total_weight > 0 else 0
    )

    normalized_score = round(normalized_score, 2)

    # Avoid treating every small positive score as BUY.
    if normalized_score >= 30:
        final_signal = "BUY"

    elif normalized_score <= -30:
        final_signal = "SELL"

    else:
        final_signal = "HOLD"

    return {
        "score": normalized_score,
        "raw_score": score,
        "confidence": round(abs(normalized_score), 2),
        "signal": final_signal,
        "reasons": reasons
    }
