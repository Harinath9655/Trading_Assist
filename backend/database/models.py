
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    ForeignKey,
    DateTime,
    UniqueConstraint,
    func,
    Text,
    Boolean
)

from database.database import Base


class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, unique=True, nullable=False)
    company_name = Column(String, nullable=False)
    exchange = Column(String, nullable=False)
    sector = Column(String)
    industry = Column(String)


class Holding(Base):
    __tablename__ = "holdings"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, nullable=False, index=True)
    quantity = Column(Float, nullable=False)
    buy_price = Column(Float, nullable=False)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)

    # Currently selected paper-trading session.
    # Ownership and active status are validated in the service layer.
    active_session_id = Column(Integer, nullable=True)


class TradingPreference(Base):
    __tablename__ = "trading_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, index=True)

    trading_style = Column(String, nullable=False)
    risk_level = Column(String, nullable=False)
    investment_amount = Column(Float, nullable=False)
    holding_period = Column(String, nullable=False)

    preferred_sectors = Column(Text, nullable=True)


class WatchlistItem(Base):
    __tablename__ = "watchlist_items"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "symbol",
            name="unique_user_watchlist_symbol"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    symbol = Column(String, nullable=False, index=True)
    created_at = Column(DateTime, server_default=func.now())


class PaperTradingSession(Base):
    __tablename__ = "paper_trading_sessions"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    starting_capital = Column(Float, nullable=False)
    cash_balance = Column(Float, nullable=False)

    status = Column(String, nullable=False, default="active")

    created_at = Column(DateTime, server_default=func.now())
    closed_at = Column(DateTime, nullable=True)


class PaperHolding(Base):
    __tablename__ = "paper_holdings"

    __table_args__ = (
        UniqueConstraint(
            "session_id",
            "symbol",
            name="unique_session_holding_symbol"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    session_id = Column(
        Integer,
        ForeignKey("paper_trading_sessions.id"),
        nullable=False,
        index=True
    )

    symbol = Column(String, nullable=False, index=True)
    quantity = Column(Float, nullable=False)
    average_buy_price = Column(Float, nullable=False)

    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())


class TradeTransaction(Base):
    __tablename__ = "trade_transactions"

    id = Column(Integer, primary_key=True, index=True)

    session_id = Column(
        Integer,
        ForeignKey("paper_trading_sessions.id"),
        nullable=False,
        index=True
    )

    symbol = Column(String, nullable=False, index=True)
    transaction_type = Column(String, nullable=False)

    quantity = Column(Float, nullable=False)
    price = Column(Float, nullable=False)
    total_amount = Column(Float, nullable=False)

    realized_pnl = Column(Float, nullable=True)

    executed_at = Column(DateTime, server_default=func.now())


class PortfolioSnapshot(Base):
    __tablename__ = "portfolio_snapshots"

    __table_args__ = (
        UniqueConstraint(
            "session_id",
            "snapshot_date",
            name="unique_session_snapshot_date"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    session_id = Column(
        Integer,
        ForeignKey("paper_trading_sessions.id"),
        nullable=False,
        index=True
    )

    snapshot_date = Column(DateTime, nullable=False)

    cash_balance = Column(Float, nullable=False)
    invested_value = Column(Float, nullable=False)
    portfolio_value = Column(Float, nullable=False)

    total_pnl = Column(Float, nullable=False)
    return_percentage = Column(Float, nullable=False)


class AIPreference(Base):
    __tablename__ = "ai_preferences"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False,
        index=True
    )

    recommendation_style = Column(
        String,
        nullable=False,
        default="Balanced"
    )

    technical_analysis = Column(
        Boolean,
        nullable=False,
        default=True
    )

    news_analysis = Column(
        Boolean,
        nullable=False,
        default=True
    )

    explanation_level = Column(
        String,
        nullable=False,
        default="Detailed"
    )

class PendingPaperTrade(Base):
    __tablename__ = "pending_paper_trades"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    session_id = Column(
        Integer,
        ForeignKey("paper_trading_sessions.id"),
        nullable=False,
        index=True
    )

    symbol = Column(String, nullable=False)
    transaction_type = Column(String, nullable=False)
    quantity = Column(Float, nullable=False)

    status = Column(
        String,
        nullable=False,
        default="pending"
    )

    created_at = Column(
        DateTime,
        server_default=func.now()
    )

    expires_at = Column(DateTime, nullable=False)

    executed_at = Column(DateTime, nullable=True)
class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Store only the SHA-256 hash, never the original refresh token.
    token_hash = Column(
        String(64),
        unique=True,
        nullable=False,
        index=True
    )

    expires_at = Column(DateTime, nullable=False)

    revoked_at = Column(DateTime, nullable=True)

    created_at = Column(
        DateTime,
        server_default=func.now()
    )