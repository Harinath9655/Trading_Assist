
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base


# -----------------------------
# Database configuration
# -----------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "trading.db"

DATABASE_URL = f"sqlite:///{DB_PATH}"

print("Database Path:", DB_PATH)


# -----------------------------
# SQLAlchemy engine
# -----------------------------

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)


SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


Base = declarative_base()


# -----------------------------
# Create database tables
# -----------------------------

def init_db():
    # Import models before create_all so SQLAlchemy
    # knows about every registered model.
    import database.models

    Base.metadata.create_all(bind=engine)
