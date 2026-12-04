import yfinance as yf

from database.database import SessionLocal, Base, engine
from database.models import Holding

# Ensure the holdings table exists without requiring a manual migration step
Base.metadata.create_all(bind=engine)


def _get_current_price(symbol):
    try:
        history = yf.Ticker(symbol).history(period="1d")

        if history.empty:
            return None

        return round(float(history["Close"].iloc[-1]), 2)

    except Exception:
        return None


def add_holding(symbol, quantity, buy_price):
    symbol = symbol.upper().strip()

    if not symbol.endswith(".NS"):
        symbol += ".NS"

    db = SessionLocal()

    try:
        holding = Holding(
            symbol=symbol,
            quantity=quantity,
            buy_price=buy_price
        )

        db.add(holding)
        db.commit()
        db.refresh(holding)

        return {
            "id": holding.id,
            "symbol": holding.symbol,
            "quantity": holding.quantity,
            "buy_price": holding.buy_price
        }

    finally:
        db.close()


def get_portfolio():
    db = SessionLocal()

    try:
        holdings = db.query(Holding).all()

        result = []
        total_invested = 0.0
        total_current_value = 0.0

        for h in holdings:
            current_price = _get_current_price(h.symbol)
            invested = round(h.quantity * h.buy_price, 2)

            if current_price is not None:
                current_value = round(h.quantity * current_price, 2)
                pnl = round(current_value - invested, 2)
                pnl_percent = round((pnl / invested) * 100, 2) if invested else 0.0
            else:
                current_value = None
                pnl = None
                pnl_percent = None

            total_invested += invested
            if current_value is not None:
                total_current_value += current_value

            result.append({
                "id": h.id,
                "symbol": h.symbol,
                "quantity": h.quantity,
                "buy_price": h.buy_price,
                "current_price": current_price,
                "invested": invested,
                "current_value": current_value,
                "pnl": pnl,
                "pnl_percent": pnl_percent
            })

        summary = {
            "total_invested": round(total_invested, 2),
            "total_current_value": round(total_current_value, 2),
            "total_pnl": round(total_current_value - total_invested, 2)
        }

        return {
            "holdings": result,
            "summary": summary
        }

    finally:
        db.close()


def delete_holding(holding_id):
    db = SessionLocal()

    try:
        holding = db.query(Holding).filter(Holding.id == holding_id).first()

        if not holding:
            return False

        db.delete(holding)
        db.commit()
        return True

    finally:
        db.close()
