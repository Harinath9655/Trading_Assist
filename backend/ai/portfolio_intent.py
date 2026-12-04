
import re


PORTFOLIO_PATTERNS = {
    "BALANCE": [
        r"\b(balance|cash balance|available balance)\b",
        r"\bhow much (money|cash|capital)\b",
        r"\bavailable cash\b",
        r"\bremaining cash\b",
    ],

    "HOLDINGS": [
        r"\b(holdings|my stocks|stocks i own|shares i own)\b",
        r"\bwhat stocks.*(hold|own)\b",
        r"\bwhich stocks.*(hold|own)\b",
        r"\bshow.*holdings\b",
    ],

    "PNL": [
        r"\b(profit and loss|p&l|pnl)\b",
        r"\b(total profit|total loss|unrealized profit)\b",
        r"\bhow much.*(profit|loss)\b",
        r"\b(am i.*(profit|loss))\b",
    ],

    "TRANSACTIONS": [
        r"\b(transaction history|trade history|recent trades)\b",
        r"\bmy trades\b",
        r"\bshow.*transactions\b",
        r"\bwhat did i (buy|sell)\b",
    ],

    "PORTFOLIO": [
        r"\b(my paper portfolio|paper trading portfolio)\b",
        r"\b(show|display|summarize).*(my portfolio)\b",
        r"\bportfolio summary\b",
        r"\boverall portfolio\b",
    ],
}


def detect_portfolio_intent(message):

    if not isinstance(message, str):
        return None

    text = message.strip().lower()

    if not text:
        return None

    for intent, patterns in PORTFOLIO_PATTERNS.items():

        for pattern in patterns:

            if re.search(pattern, text):
                return intent

    return None
