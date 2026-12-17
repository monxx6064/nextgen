from __future__ import annotations

import pandas as pd
from fastapi import APIRouter, Depends, Query

from app.api.deps import get_current_user
from app.providers.base import now_ist_iso
from app.providers.registry import active_provider
from app.schemas.schemas import DataStatus, Timeframe
from app.services.store import store
from app.signals.engine import generate_signal

router = APIRouter(prefix="/signals", tags=["AI Signals"])


@router.get("")
async def list_signals(
    timeframe: Timeframe = Query(default="15m"),
    current_user: dict = Depends(get_current_user),
) -> dict:
    symbols = ["NIFTY 50", "NIFTY BANK", "RELIANCE", "TCS", "HDFCBANK", "ICICIBANK", "INFY"]
    signals = []
    for sym in symbols:
        resp = await active_provider.get_candles(sym, timeframe=timeframe, limit=120)
        if resp.candles:
            df = pd.DataFrame([c.model_dump() for c in resp.candles])
            sig = generate_signal(sym, df, timeframe=timeframe, source=resp.source, data_status=resp.data_status)
            if sig:
                signals.append(sig.model_dump())
                store.signal_history.append(sig.model_dump())
    return {
        "signals": signals,
        "count": len(signals),
        "confidence_disclosure": "Confidence scores are deterministic RULE_BASED_SCORE values (0-100), not statistically calibrated probabilities.",
        "source": active_provider.name,
        "data_status": active_provider.health()["data_freshness"] if signals else DataStatus.DATA_UNAVAILABLE.value,
        "timestamp": now_ist_iso(),
        "message": None if signals else "DATA UNAVAILABLE: Connect a licensed market data provider or historical CSV folder to generate signals.",
    }


@router.get("/history")
async def get_signal_history(
    limit: int = Query(default=50, ge=1, le=500),
    current_user: dict = Depends(get_current_user),
) -> dict:
    return {
        "history": list(reversed(store.signal_history[-limit:])),
        "count": len(store.signal_history),
        "timestamp": now_ist_iso(),
    }


@router.get("/{symbol}")
async def get_symbol_signal(
    symbol: str,
    timeframe: Timeframe = Query(default="15m"),
    current_user: dict = Depends(get_current_user),
) -> dict:
    resp = await active_provider.get_candles(symbol, timeframe=timeframe, limit=120)
    if not resp.candles:
        return {
            "symbol": symbol.upper(),
            "timeframe": timeframe,
            "signal": None,
            "source": resp.source,
            "data_status": resp.data_status.value,
            "timestamp": now_ist_iso(),
            "message": "DATA UNAVAILABLE: Cannot compute signal without verified candle data.",
        }
    df = pd.DataFrame([c.model_dump() for c in resp.candles])
    sig = generate_signal(symbol, df, timeframe=timeframe, source=resp.source, data_status=resp.data_status)
    return {
        "symbol": symbol.upper(),
        "timeframe": timeframe,
        "signal": sig.model_dump() if sig else None,
        "source": resp.source,
        "data_status": resp.data_status.value,
        "timestamp": now_ist_iso(),
    }
