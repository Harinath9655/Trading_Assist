# utils/validators.py

def validate_symbol(symbol):

    symbol = symbol.upper().strip()

    if not symbol.endswith(".NS"):
        symbol += ".NS"

    return symbol