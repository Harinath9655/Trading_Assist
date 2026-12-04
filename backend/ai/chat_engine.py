
import re

from service.personalized_recommendation_service import (
    generate_personalized_recommendation
)


GREETINGS = {
    "hi", "hello", "hey",
    "good morning", "good afternoon", "good evening"
}


STOPWORDS = {
    "THE", "WHAT", "HOW", "ABOUT", "STOCK", "SHOULD",
    "BUY", "SELL", "NOW", "TODAY", "PRICE", "OF", "AND",
    "FOR", "DOING", "ME", "TELL", "CAN", "YOU", "PLEASE",
    "WITH", "ON", "A", "AN", "MY", "NSE", "BSE", "STOCKS",
    "SHARE", "SHARES", "I", "AM", "ARE", "WAS", "WERE",
    "IT", "TO", "IN", "UP", "DOWN", "GOOD", "BAD", "THAT",
    "THIS", "COMPANY", "ANALYZE", "ANALYSE", "ANALYSIS",
    "RECOMMEND", "RECOMMENDATION", "INVEST", "INVESTMENT",
    "PERFORMANCE", "IS", "DO", "DOES", "WILL", "BE",
    "LATEST", "NEWS", "MARKET", "MILO", "PLEASE"
}


COMPANY_ALIASES = {
    "TATA MOTORS": "TATAMOTORS",
    "TATA STEEL": "TATASTEEL",
    "TATA POWER": "TATAPOWER",
    "TATA CONSUMER": "TATACONSUM",
    "TATA CONSULTANCY SERVICES": "TCS",
    "TCS": "TCS",
    "INFOSYS": "INFY",
    "HDFC BANK": "HDFCBANK",
    "ICICI BANK": "ICICIBANK",
    "STATE BANK OF INDIA": "SBIN",
    "SBI": "SBIN",
    "RELIANCE INDUSTRIES": "RELIANCE",
    "RELIANCE": "RELIANCE",
    "WIPRO": "WIPRO",
    "ITC": "ITC",
    "BHARTI AIRTEL": "BHARTIARTL",
    "AXIS BANK": "AXISBANK",
    "MARUTI SUZUKI": "MARUTI",
    "HINDUSTAN UNILEVER": "HINDUNILVR",
    "HUL": "HINDUNILVR",
    "LARSEN AND TOUBRO": "LT",
    "L&T": "LT",
    "BAJAJ FINANCE": "BAJFINANCE",
    "SUN PHARMA": "SUNPHARMA",
    "ADANI PORTS": "ADANIPORTS",
    "ADANI ENTERPRISES": "ADANIENT",
}


# Precompile aliases once instead of sorting and compiling
# regular expressions for every chat message.
SORTED_ALIASES = sorted(
    COMPANY_ALIASES.items(),
    key=lambda item: len(item[0]),
    reverse=True
)

ALIAS_PATTERNS = [
    (
        re.compile(
            r"(?<![A-Z0-9])"
            + re.escape(company)
            + r"(?![A-Z0-9])"
        ),
        symbol
    )
    for company, symbol in SORTED_ALIASES
]


# Explicit stock-related wording makes unknown ticker extraction safer.
TICKER_CONTEXT_PATTERN = re.compile(
    r"\b(?:stock|share|ticker|symbol|analyse|analyze|"
    r"analysis|recommendation|recommend|buy|sell|"
    r"about|for)\s+"
    r"([A-Z][A-Z0-9&.-]{1,19})\b",
    re.IGNORECASE
)

TICKER_PATTERN = re.compile(
    r"(?<![A-Z0-9])"
    r"([A-Z][A-Z0-9&-]{1,19})"
    r"(?:\.NS)?"
    r"(?![A-Z0-9])"
)


def _extract_symbol(message):

    if not isinstance(message, str):
        return None

    text = message.strip()

    if not text:
        return None

    upper_text = text.upper()

    # 1. Match known company names.
    for pattern, symbol in ALIAS_PATTERNS:
        if pattern.search(upper_text):
            return symbol

    # 2. Explicit NSE ticker, such as TATAMOTORS.NS.
    explicit_match = re.search(
        r"\b([A-Z][A-Z0-9&-]{1,19})\.NS\b",
        upper_text
    )

    if explicit_match:
        candidate = explicit_match.group(1)

        if candidate not in STOPWORDS:
            return candidate

    # 3. Ticker following stock-related wording.
    context_match = TICKER_CONTEXT_PATTERN.search(upper_text)

    if context_match:
        candidate = context_match.group(1).upper()

        if candidate not in STOPWORDS:
            return candidate

    # 4. A standalone ticker, e.g. "ABC".
    if re.fullmatch(
        r"[A-Z][A-Z0-9&-]{1,19}",
        upper_text
    ):
        if upper_text not in STOPWORDS:
            return upper_text

    # 5. Search remaining ticker-like words.
    matches = TICKER_PATTERN.finditer(upper_text)

    for match in matches:
        candidate = match.group(1)

        if candidate not in STOPWORDS:
            return candidate

    return None


def get_chat_response(
    message,
    trading_preference=None,
    ai_preferences=None
):

    text = (message or "").strip()

    if not text:
        return (
            'Ask me about an NSE stock, '
            'e.g. "How is RELIANCE doing?"'
        )

    # Greeting detection.
    if text.lower() in GREETINGS:
        return (
            "Hey! I'm Milo, your stock analysis assistant. "
            "Ask me about an NSE stock, such as TCS, INFY "
            "or RELIANCE."
        )

    # Identify the stock before checking preferences.
    symbol = _extract_symbol(text)

    if not symbol:
        return (
            "I couldn't identify the stock symbol. "
            "Try a company name or NSE ticker, "
            'for example "Should I buy TCS?"'
        )

    # Preferences are required only for stock analysis.
    if trading_preference is None:
        return (
            "Please save your trading preferences in Settings "
            "before requesting personalized stock analysis."
        )

    # Default AI preferences.
    preferences = {
        "recommendation_style": "Balanced",
        "technical_analysis": True,
        "news_analysis": True,
        "explanation_level": "Detailed",
    }

    if ai_preferences:
        preferences.update(ai_preferences)

    # Generate personalized recommendation.
    try:

        report = generate_personalized_recommendation(
            symbol=symbol,
            trading_preference=trading_preference,
            ai_preferences=preferences
        )

    except Exception as error:

        print("AI Chat recommendation error:", error)

        return (
            "I couldn't complete the stock analysis right now. "
            "Please try again later."
        )

    if not report or not report.get("success"):

        if report:
            return (
                f"I couldn't find reliable data for {symbol}. "
                f"{report.get('message', 'Please check the symbol.')}"
            )

        return "Stock analysis is currently unavailable."

    # Extract recommendation data.
    stock_symbol = report["symbol"]
    current_price = report["current_price"]
    recommendation = report["recommendation"]
    score = report["score"]
    confidence = report["confidence"]

    if score is None:

        return (
            f"{stock_symbol} is currently trading around "
            f"₹{current_price}.\n"
            "A recommendation could not be generated because "
            "no enabled analysis source returned usable data. "
            "Please check your analysis settings."
        )

    explanation_level = preferences["explanation_level"]

    # Brief response.
    if explanation_level == "Brief":

        return (
            f"{stock_symbol}\n"
            f"Current Price: ₹{current_price}\n"
            f"Recommendation: {recommendation}\n"
            f"Signal Strength: {confidence}%"
        )

    # Detailed response.
    response = (
        f"Stock: {stock_symbol}\n"
        f"Current Price: ₹{current_price}\n"
        f"Recommendation: {recommendation}\n"
        f"Personalized Score: {score}\n"
        f"Signal Strength: {confidence}%\n"
    )

    if report.get("technical_score") is not None:
        response += (
            f"\nTechnical Score: {report['technical_score']}"
        )

    if report.get("news_score") is not None:
        response += (
            f"\nNews Sentiment Score: {report['news_score']}"
        )

    if report.get("news_status") == "UNAVAILABLE":
        response += (
            "\nNews Analysis: No usable news data available."
        )

    elif report.get("news_status") == "ERROR":
        response += (
            "\nNews Analysis: Temporarily unavailable."
        )

    response += "\n\nReasons:\n"

    response += "\n".join(
        f"- {reason}"
        for reason in report.get("reasons", [])
    )

    # Advanced response.
    if explanation_level == "Advanced":

        response += (
            "\n\nDetailed Configuration:\n"
            f"- Recommendation Style: "
            f"{preferences['recommendation_style']}\n"
            f"- Risk Level: "
            f"{trading_preference.risk_level}\n"
            f"- Trading Style: "
            f"{trading_preference.trading_style}\n"
            f"- Holding Period: "
            f"{trading_preference.holding_period}\n"
            f"- Technical Analysis: "
            f"{'Enabled' if preferences['technical_analysis'] else 'Disabled'}\n"
            f"- News Analysis: "
            f"{'Enabled' if preferences['news_analysis'] else 'Disabled'}\n"
            f"- News Status: "
            f"{report.get('news_status', 'UNKNOWN')}\n"
            "\nInterpretation:\n"
            "The recommendation is generated from the enabled "
            "analysis sources and your saved trading preferences. "
            "Signal strength represents score magnitude, not "
            "the probability of a profitable trade.\n"
            "\nRisk Notice:\n"
            "This is an indicator-based assessment, not a "
            "guarantee of future market performance. "
            "Always apply independent research and risk management."
        )

    return response
