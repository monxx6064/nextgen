from __future__ import annotations

import uuid
import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_current_user
from app.backtesting.engine import run_backtest
from app.core.audit import audit_logger
from app.providers.base import now_ist_iso
from app.providers.registry import active_provider
from app.schemas.schemas import (
    AlertCreateRequest,
    BacktestRunRequest,
    PaperTradeCreateRequest,
    StrategyCreateRequest,
)
from app.services.store import store
from app.strategies.engine import STRATEGY_CATALOG

router = APIRouter(tags=["Strategies, Backtesting, Paper Portfolio, Alerts"])


@router.get("/strategies")
def list_strategies(current_user: dict = Depends(get_current_user)) -> dict:
    return {
        "catalog": STRATEGY_CATALOG,
        "user_strategies": store.strategies.get(current_user["id"], []),
        "timestamp": now_ist_iso(),
    }


@router.post("/strategies", status_code=status.HTTP_201_CREATED)
def create_strategy(payload: StrategyCreateRequest, current_user: dict = Depends(get_current_user)) -> dict:
    item = {
        "id": str(uuid.uuid4()),
        "user_id": current_user["id"],
        **payload.model_dump(),
        "created_at": now_ist_iso(),
    }
    store.strategies.setdefault(current_user["id"], []).append(item)
    audit_logger.record("STRATEGY_CREATE", "/api/v1/strategies", user_id=current_user["id"], metadata={"name": payload.name})
    return item


@router.post("/backtest/run")
async def execute_backtest(payload: BacktestRunRequest, current_user: dict = Depends(get_current_user)) -> dict:
    candles_list = payload.candles
    data_source = payload.data_source
    if not candles_list:
        resp = await active_provider.get_candles(payload.symbol, timeframe=payload.timeframe, limit=500)
        candles_list = resp.candles
        data_source = resp.source
    df = pd.DataFrame([c.model_dump() for c in candles_list]) if candles_list else pd.DataFrame()
    result = run_backtest(
        df=df,
        symbol=payload.symbol,
        strategy_type=payload.strategy_type,
        timeframe=payload.timeframe,
        initial_capital_inr=payload.initial_capital_inr,
        stop_loss_pct=payload.stop_loss_pct,
        target_pct=payload.target_pct,
        slippage_bps=payload.slippage_bps,
        segment=payload.segment,
        data_source=data_source,
    )
    audit_logger.record("BACKTEST_RUN", "/api/v1/backtest/run", user_id=current_user["id"], metadata={"symbol": payload.symbol})
    return result


@router.get("/portfolio")
def get_paper_portfolio(current_user: dict = Depends(get_current_user)) -> dict:
    return store.get_portfolio(current_user["id"])


@router.post("/portfolio/paper-trade", status_code=status.HTTP_201_CREATED)
def create_paper_trade(payload: PaperTradeCreateRequest, current_user: dict = Depends(get_current_user)) -> dict:
    try:
        trade = store.add_paper_trade(current_user["id"], payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    audit_logger.record("PAPER_TRADE_OPEN", "/api/v1/portfolio/paper-trade", user_id=current_user["id"], metadata={"symbol": payload.symbol})
    return trade


@router.get("/alerts")
def list_alerts(current_user: dict = Depends(get_current_user)) -> dict:
    return {
        "alerts": store.alerts.get(current_user["id"], []),
        "timestamp": now_ist_iso(),
    }


@router.post("/alerts", status_code=status.HTTP_201_CREATED)
def create_alert(payload: AlertCreateRequest, current_user: dict = Depends(get_current_user)) -> dict:
    alert = {
        "id": str(uuid.uuid4()),
        "user_id": current_user["id"],
        "symbol": payload.symbol.upper(),
        "alert_type": payload.alert_type,
        "condition": payload.condition,
        "channel": payload.channel,
        "is_active": True,
        "created_at": now_ist_iso(),
    }
    store.alerts.setdefault(current_user["id"], []).append(alert)
    audit_logger.record("ALERT_CREATE", "/api/v1/alerts", user_id=current_user["id"], metadata={"symbol": payload.symbol})
    return alert
