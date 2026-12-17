from fastapi import APIRouter
from app.api.v1 import auth, market, signals, screener_options_news, strategies_backtest_portfolio_alerts

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(market.router)
api_router.include_router(signals.router)
api_router.include_router(screener_options_news.router)
api_router.include_router(strategies_backtest_portfolio_alerts.router)
