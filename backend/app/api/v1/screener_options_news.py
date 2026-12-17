from __future__ import annotations

import pandas as pd
from fastapi import APIRouter, Depends, Query

from app.api.deps import get_current_user
from app.indicators.engine import compute_all_indicators, compute_opening_range, compute_pivots_and_cpr
from app.news.service import news_service
from app.providers.base import now_ist_iso
from app.providers.registry import active_provider
from app.schemas.schemas import DataStatus, Timeframe
from app.screener.engine import SUPPORTED_FILTERS, evaluate_stock_for_screener, filter_and_sort_screener
from app.signals.engine import analyze_volume, generate_signal

router = APIRouter(tags=["Screener, Analysis, Options, News, FII/DII"])


@router.get("/screener")
async def run_screener(
    filter_name: str | None = Query(default=None),
    search: str | None = Query(default=None),
    sort_by: str = Query(default="percentage_change"),
    timeframe: Timeframe = Query(default="1d"),
    current_user: dict = Depends(get_current_user),
) -> dict:
    universe = ["RELIANCE", "TCS", "HDFCBANK", "ICICIBANK", "INFY", "SBIN", "BHARTIARTL", "ITC", "LT", "TATAMOTORS"]
    rows = []
    for sym in universe:
        resp = await active_provider.get_candles(sym, timeframe=timeframe, limit=120)
        if resp.candles:
            df = pd.DataFrame([c.model_dump() for c in resp.candles])
            item = evaluate_stock_for_screener(sym, df)
            if item:
                rows.append(item)
    filtered = filter_and_sort_screener(rows, filter_name=filter_name, search=search, sort_by=sort_by)
    return {
        "supported_filters": SUPPORTED_FILTERS,
        "results": filtered,
        "count": len(filtered),
        "source": active_provider.name,
        "data_status": active_provider.health()["data_freshness"] if rows else DataStatus.DATA_UNAVAILABLE.value,
        "timestamp": now_ist_iso(),
        "message": None if rows else "DATA UNAVAILABLE: Screener requires connected market data or historical OHLCV files.",
    }


@router.get("/stocks/{symbol}/analysis")
async def get_stock_analysis(
    symbol: str,
    timeframe: Timeframe = Query(default="15m"),
    current_user: dict = Depends(get_current_user),
) -> dict:
    quote = await active_provider.get_quote(symbol)
    candles_resp = await active_provider.get_candles(symbol, timeframe=timeframe, limit=200)
    if not candles_resp.candles:
        return {
            "symbol": symbol.upper(),
            "quote": quote.model_dump(),
            "indicators": None,
            "pivots_cpr": None,
            "opening_range": None,
            "volume_analysis": None,
            "signal": None,
            "source": candles_resp.source,
            "data_status": candles_resp.data_status.value,
            "timestamp": now_ist_iso(),
            "message": "DATA UNAVAILABLE: Connect a market data provider to compute full technical & NIFTY/stock analysis.",
        }
    df = pd.DataFrame([c.model_dump() for c in candles_resp.candles])
    enriched = compute_all_indicators(df)
    prev = enriched.iloc[-2] if len(enriched) >= 2 else enriched.iloc[-1]
    pivots = compute_pivots_and_cpr(float(prev["high"]), float(prev["low"]), float(prev["close"]))
    orb = compute_opening_range(enriched)
    vol = analyze_volume(enriched)
    sig = generate_signal(symbol, df, timeframe=timeframe, source=candles_resp.source, data_status=candles_resp.data_status)
    return {
        "symbol": symbol.upper(),
        "quote": quote.model_dump(),
        "pivots_cpr": pivots,
        "opening_range": orb,
        "volume_analysis": vol,
        "signal": sig.model_dump() if sig else None,
        "source": candles_resp.source,
        "data_status": candles_resp.data_status.value,
        "timestamp": now_ist_iso(),
    }


@router.get("/options/chain/{symbol}")
async def get_options_chain(symbol: str, current_user: dict = Depends(get_current_user)) -> dict:
    return await active_provider.get_option_chain(symbol)


@router.get("/news")
async def get_news(category: str | None = Query(default=None), current_user: dict = Depends(get_current_user)) -> dict:
    return news_service.list_news(category=category)


@router.get("/institutional/fii-dii")
async def get_fii_dii(current_user: dict = Depends(get_current_user)) -> dict:
    return news_service.get_fii_dii()
