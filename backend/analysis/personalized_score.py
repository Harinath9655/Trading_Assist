
def calculate_personalized_score(
    analysis_report,
    trading_style,
    risk_level,
    holding_period,
    ai_preferences=None,
    news_sentiment=None
):
    ai_preferences = ai_preferences or {}

    recommendation_style = ai_preferences.get(
        "recommendation_style", "Balanced"
    )

    technical_enabled = ai_preferences.get(
        "technical_analysis", True
    )

    news_enabled = ai_preferences.get(
        "news_analysis", True
    )

    explanation_level = ai_preferences.get(
        "explanation_level", "Detailed"
    )

    # --------------------------------
    # 1. TECHNICAL ANALYSIS WEIGHTS
    # --------------------------------

    weights = {
        "RSI": 15,
        "EMA": 20,
        "SMA": 15,
        "MACD": 20,
        "BOLLINGER": 10,
        "ADX": 15,
        "VOLUME": 5
    }

    style = (trading_style or "").lower()

    if "intraday" in style:
        weights["RSI"] += 5
        weights["MACD"] += 5
        weights["VOLUME"] += 5

    elif "swing" in style:
        weights["EMA"] += 5
        weights["MACD"] += 5
        weights["ADX"] += 5

    elif "long" in style:
        weights["SMA"] += 5
        weights["EMA"] += 5
        weights["ADX"] += 5

    # Holding period adjustments
    if holding_period == "1 Day":
        weights["RSI"] += 5
        weights["VOLUME"] += 5

    elif holding_period == "2-7 Days":
        weights["EMA"] += 5
        weights["MACD"] += 5

    elif holding_period == "1-4 Weeks":
        weights["EMA"] += 5
        weights["SMA"] += 5

    elif holding_period == "1+ Months":
        weights["SMA"] += 5
        weights["ADX"] += 5

    # --------------------------------
    # 2. CALCULATE TECHNICAL SCORE
    # --------------------------------

    technical_total = 0
    total_weight = 0
    reasons = []

    if technical_enabled:
        details = analysis_report.get("details", [])

        for result in details:
            indicator = str(
                result.get("indicator", "")
            ).upper()

            signal = str(
                result.get("signal", "")
            ).upper()

            reason = result.get("reason", "")

            if indicator not in weights:
                continue

            weight = weights[indicator]

            # Only recognized BUY, SELL and HOLD signals
            # contribute to the technical score.
            if signal not in ("BUY", "SELL", "HOLD", "NEUTRAL"):
                continue

            total_weight += weight

            if signal == "BUY":
                technical_total += weight

            elif signal == "SELL":
                technical_total -= weight

            if reason:
                reasons.append(
                    f"{indicator}: {reason}"
                )

    technical_score = (
        (technical_total / total_weight) * 100
        if total_weight > 0
        else None
    )

    # --------------------------------
    # 3. CALCULATE NEWS SCORE
    # --------------------------------

    news_score = None

    if news_enabled and news_sentiment:
        positive = max(
            0, int(news_sentiment.get("positive", 0))
        )

        negative = max(
            0, int(news_sentiment.get("negative", 0))
        )

        neutral = max(
            0, int(news_sentiment.get("neutral", 0))
        )

        total_news = positive + negative + neutral

        # Require at least three articles to reduce
        # the influence of very small news samples.
        if total_news >= 3:
            news_score = (
                (positive - negative) / total_news
            ) * 100

            reasons.append(
                f"News sentiment: {positive} positive, "
                f"{negative} negative, "
                f"{neutral} neutral articles."
            )

        elif total_news > 0:
            reasons.append(
                f"Only {total_news} news article(s) available. "
                "News score excluded because the sample is too small."
            )

    # --------------------------------
    # 4. COMBINE AVAILABLE SOURCES
    # --------------------------------

    if technical_score is None and news_score is None:
        return {
            "score": None,
            "confidence": 0,
            "signal": "NO SIGNAL",
            "reasons": [],
            "technical_score": None,
            "news_score": None,
            "analysis_sources": {
                "technical_analysis": False,
                "news_analysis": False
            },
            "explanation_level": explanation_level,
            "message": (
                "No usable analysis data is available. "
                "Enable an analysis source or check the available data."
            )
        }

    if technical_score is not None and news_score is not None:
        # Technical indicators receive greater weight because
        # the current news sentiment engine is keyword-based.
        final_score = (
            technical_score * 0.85 +
            news_score * 0.15
        )

    elif technical_score is not None:
        final_score = technical_score

    else:
        # News-only analysis cannot generate STRONG BUY
        # or STRONG SELL recommendations.
        final_score = max(
            -60,
            min(60, news_score)
        )

        reasons.append(
            "This is a news-only assessment. "
            "Technical confirmation is unavailable."
        )

    # --------------------------------
    # 5. RECOMMENDATION STYLE THRESHOLDS
    # --------------------------------

    style_name = str(
        recommendation_style
    ).strip().lower()

    if style_name == "conservative":
        buy_threshold = 65
        strong_buy_threshold = 85
        sell_threshold = -40
        strong_sell_threshold = -65

    elif style_name == "aggressive":
        buy_threshold = 30
        strong_buy_threshold = 65
        sell_threshold = -30
        strong_sell_threshold = -65

    else:
        buy_threshold = 40
        strong_buy_threshold = 70
        sell_threshold = -40
        strong_sell_threshold = -70

    # --------------------------------
    # 6. RISK TOLERANCE ADJUSTMENT
    # --------------------------------

    risk = str(
        risk_level or "Medium"
    ).strip().lower()

    if risk == "low":
        # More confirmation required before issuing a signal.
        buy_threshold += 5
        strong_buy_threshold += 5
        sell_threshold -= 5
        strong_sell_threshold -= 5

    elif risk == "high":
        # Less restrictive thresholds for higher risk tolerance.
        buy_threshold -= 5
        strong_buy_threshold -= 5
        sell_threshold += 5
        strong_sell_threshold += 5

    # --------------------------------
    # 7. GENERATE FINAL SIGNAL
    # --------------------------------

    if final_score >= strong_buy_threshold:
        signal = "STRONG BUY"

    elif final_score >= buy_threshold:
        signal = "BUY"

    elif final_score <= strong_sell_threshold:
        signal = "STRONG SELL"

    elif final_score <= sell_threshold:
        signal = "SELL"

    else:
        signal = "HOLD"

    # This is signal strength, not probability of success.
    confidence = round(abs(final_score), 2)

    # --------------------------------
    # 8. EXPLANATION DETAIL
    # --------------------------------

    if explanation_level == "Brief":
        reasons = reasons[:2]

    elif explanation_level == "Detailed":
        reasons = reasons[:5]

    # Advanced retains all available reasons.

    # --------------------------------
    # 9. FINAL RESPONSE
    # --------------------------------

    return {
        "score": round(final_score, 2),
        "confidence": confidence,
        "signal": signal,
        "reasons": reasons,

        "technical_score": (
            round(technical_score, 2)
            if technical_score is not None else None
        ),

        "news_score": (
            round(news_score, 2)
            if news_score is not None else None
        ),

        "analysis_sources": {
            "technical_analysis": technical_score is not None,
            "news_analysis": news_score is not None
        },

        "explanation_level": explanation_level
    }
