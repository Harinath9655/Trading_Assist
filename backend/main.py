
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.auth import router as auth_router
from api.market import router as market_router
from api.recommendation import router as recommendation_router
from api.chart import router as chart_router
from api.news import router as news_router
from api.portfolio import router as portfolio_router
from api.ai_chat import router as ai_chat_router
from api.ml import router as ml_router
from api.trading_preferences import router as trading_preferences_router
from api.watchlist import router as watchlist_router
from api.stock_price import router as stock_price_router
from api.paper_trading import router as paper_trading_router
from api.ai_preferences import router as ai_preferences_router
from database.database import init_db


app = FastAPI(
    title="AI Trading Assistant API",
    version="1.0.0"
)


# -----------------------------
# CORS configuration
# -----------------------------

frontend_origins = os.getenv(
    "FRONTEND_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173"
)

allowed_origins = [
    origin.strip()
    for origin in frontend_origins.split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -----------------------------
# Home
# -----------------------------

@app.get("/")
def home():
    return {
        "message": "Welcome to AI Trading Assistant API 🚀"
    }


# -----------------------------
# API routers
# -----------------------------

app.include_router(
    market_router,
    prefix="/api",
    tags=["Market"]
)

app.include_router(
    recommendation_router,
    prefix="/api",
    tags=["Recommendation"]
)

app.include_router(
    chart_router,
    prefix="/api",
    tags=["Chart"]
)

app.include_router(
    news_router,
    prefix="/api",
    tags=["News"]
)

app.include_router(
    portfolio_router,
    prefix="/api",
    tags=["Portfolio"]
)

app.include_router(
    ai_chat_router,
    prefix="/api",
    tags=["AI Chat"]
)

app.include_router(
    ml_router,
    prefix="/api",
    tags=["ML"]
)

app.include_router(
    auth_router,
    prefix="/api",
    tags=["Authentication"]
)

app.include_router(
    trading_preferences_router,
    prefix="/api",
    tags=["Trading Preferences"]
)

app.include_router(
    watchlist_router,
    prefix="/api/watchlist",
    tags=["Watchlist"]
)

app.include_router(
    stock_price_router,
    prefix="/api/stock-price",
    tags=["Stock Price"]
)

app.include_router(
    paper_trading_router,
    prefix="/api/paper-trading",
    tags=["Paper Trading"]
)

app.include_router(
    ai_preferences_router,
    prefix="/api"
)


@app.on_event("startup")
def startup_event():
    init_db()
