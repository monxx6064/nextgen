from __future__ import annotations

import pandas as pd
from fastapi import APIRouter, Depends, Query

from app.api.deps import get_current_user
from app.providers.base import now_ist_iso
from app.providers.registry import active_provider
from app.schemas.schemas import CandlesResponse, DataStatus, MarketQuote, Timeframe
from app.signals.engine import analyze_volume

router = APIRouter(prefix="/market", tags=["Market Data"])

GLOBAL_SYMBOLS = [
    "GIFT NIFTY",
    "DOW JONES",
    "NASDAQ",
    "S&P 500",
    "US DOLLAR INDEX",
    "CRUDE OIL",
    "GOLD",
    "BITCOIN",
]


@router.get("/overview")
async def get_market_overview(current_user: dict = Depends(get_current_user)) -> dict:
    indices = await active_provider.get_indices()
    health = active_provider.health()
    return {
        "trading_mode": "SIGNALS_ONLY",
        "order_execution_enabled": False,
        "timezone": "Asia/Kolkata",
        "currency": "INR",
        "provider": health,
        "indian_indices": [i.model_dump() for i in indices],
        "global_markets": [
            {
                "symbol": sym,
                "ltp": None,
                "percentage_change": None,
                "source": health["provider_name"],
                "data_status": DataStatus.DATA_UNAVAILABLE.value,
                "timestamp": now_ist_iso(),
            }
            for sym in GLOBAL_SYMBOLS
        ],
        "market_breadth": {
            "advances": None,
            "declines": None,
            "unchanged": None,
            "sentiment": "DATA_UNAVAILABLE",
            "data_status": DataStatus.DATA_UNAVAILABLE.value,
        },
        "market_statistics": {
            "total_market_volume": None,
            "total_traded_value_inr_cr": None,
            "top_gainers": [],
            "top_losers": [],
            "highest_volume_stocks": [],
            "unusual_volume": [],
            "sector_performance": [],
            "data_status": DataStatus.DATA_UNAVAILABLE.value,
        },
        "timestamp": now_ist_iso(),
    }


@router.get("/indices", response_model=list[MarketQuote])
async def get_indices(current_user: dict = Depends(get_current_user)) -> list[MarketQuote]:
    return await active_provider.get_indices()


@router.get("/quote/{symbol}", response_model=MarketQuote)
async def get_quote(symbol: str, current_user: dict = Depends(get_current_user)) -> MarketQuote:
    return await active_provider.get_quote(symbol)


@router.get("/candles/{symbol}", response_model=CandlesResponse)
async def get_candles(
    symbol: str,
    timeframe: Timeframe = Query(default="15m"),
    limit: int = Query(default=200, ge=10, le=1000),
    current_user: dict = Depends(get_current_user),
) -> CandlesResponse:
    return await active_provider.get_candles(symbol, timeframe=timeframe, limit=limit)


@router.get("/volume/{symbol}")
async def get_volume_analysis(
    symbol: str,
    timeframe: Timeframe = Query(default="15m"),
    current_user: dict = Depends(get_current_user),
) -> dict:
    candles_resp = await active_provider.get_candles(symbol, timeframe=timeframe, limit=100)
    if not candles_resp.candles:
        return {
            "symbol": symbol.upper(),
            "timeframe": timeframe,
            "source": candles_resp.source,
            "data_status": candles_resp.data_status.value,
            "timestamp": now_ist_iso(),
            "volume_analysis": {
                "volume_available": False,
                "current_volume": None,
                "relative_volume": None,
                "alerts": [],
                "message": "DATA UNAVAILABLE: No OHLCV feed connected for volume analysis.",
            },
        }
    df = pd.DataFrame([c.model_dump() for c in candles_resp.candles])
    return {
        "symbol": symbol.upper(),
        "timeframe": timeframe,
        "source": candles_resp.source,
        "data_status": candles_resp.data_status.value,
        "timestamp": now_ist_iso(),
        "volume_analysis": analyze_volume(df),
    }
