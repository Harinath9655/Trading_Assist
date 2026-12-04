
import re


# Supported explicit BUY/SELL command formats:
#
# BUY 5 TCS
# BUY 5 shares of TCS
# BUY TCS 5
# Buy 5 TCS shares
# SELL 2 INFY
# SELL 2 shares of RELIANCE
# SELL RELIANCE 2

TRADE_PATTERNS = [
    re.compile(
        r"^\s*(BUY|SELL)\s+(\d+)\s+"
        r"(?:(?:SHARES?)\s+(?:OF\s+)?)?"
        r"([A-Z][A-Z0-9&.-]{0,19})"
        r"(?:\s+SHARES?)?\s*[.!]?\s*$",
        re.IGNORECASE
    ),

    re.compile(
        r"^\s*(BUY|SELL)\s+"
        r"([A-Z][A-Z0-9&.-]{0,19})\s+"
        r"(\d+)\s*(?:SHARES?)?\s*[.!]?\s*$",
        re.IGNORECASE
    )
]


def detect_trade_intent(message):

    """
    Detect explicit BUY/SELL paper-trading commands.

    Returns:
        {
            "transaction_type": "BUY",
            "quantity": 5,
            "symbol": "TCS"
        }

    Returns None for ordinary questions or unsupported messages.
    """

    if not isinstance(message, str):
        return None

    message = message.strip()

    if not message:
        return None

    for index, pattern in enumerate(TRADE_PATTERNS):

        match = pattern.fullmatch(message)

        if not match:
            continue

        transaction_type = match.group(1).upper()

        if index == 0:
            quantity = int(match.group(2))
            symbol = match.group(3).upper()
        else:
            symbol = match.group(2).upper()
            quantity = int(match.group(3))

        if quantity <= 0:
            return None

        if quantity > 100000:
            return None

        return {
            "transaction_type": transaction_type,
            "quantity": quantity,
            "symbol": symbol
        }

    return None
