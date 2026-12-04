
def generate_recommendation(score_report):

    score = score_report["score"]

    if score >= 70:
        recommendation = "STRONG BUY"

    elif score >= 30:
        recommendation = "BUY"

    elif score <= -70:
        recommendation = "STRONG SELL"

    elif score <= -30:
        recommendation = "SELL"

    else:
        recommendation = "HOLD"

    return {
        "recommendation": recommendation,
        "score": score,
        "confidence": score_report["confidence"]
    }


def print_recommendation(recommendation_report):

    print("\n" + "=" * 50)
    print("            RECOMMENDATION")
    print("=" * 50)

    print(
        f"\nSignal     : "
        f"{recommendation_report['recommendation']}"
    )

    print(
        f"Score      : "
        f"{recommendation_report['score']}/100"
    )

    print(
        f"Confidence : "
        f"{recommendation_report['confidence']}%"
    )

    print("\n" + "=" * 50)
