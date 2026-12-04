POSITIVE_WORDS = [
    "profit",
    "growth",
    "record",
    "strong",
    "surge",
    "gain",
    "expansion",
    "upgrade",
    "beat"
]

NEGATIVE_WORDS = [
    "loss",
    "decline",
    "fall",
    "fraud",
    "downgrade",
    "drop",
    "lawsuit",
    "weak",
    "miss"
]


def analyze_sentiment(news):

    positive = 0

    negative = 0

    neutral = 0

    for article in news:

        text = (
            article["title"] + " " +
            str(article["description"])
        ).lower()

        if any(word in text for word in POSITIVE_WORDS):

            positive += 1

        elif any(word in text for word in NEGATIVE_WORDS):

            negative += 1

        else:

            neutral += 1

    return {

        "positive": positive,

        "negative": negative,

        "neutral": neutral
    }