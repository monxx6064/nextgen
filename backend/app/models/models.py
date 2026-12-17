"""Complete SQLAlchemy 2.0 ORM definitions for all 23 NextGen Market AI tables."""
from __future__ import annotations

import uuid
from datetime import datetime, date
from typing import Optional

from sqlalchemy import (
    BigInteger, Boolean, Date, DateTime, ForeignKey, Integer, JSON, Numeric,
    SmallInteger, String, Text, UniqueConstraint, func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class User(Base):
    __tablename__ = "users"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(32), default="analyst", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class UserSettings(Base):
    __tablename__ = "user_settings"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    language: Mapped[str] = mapped_column(String(10), default="en")
    theme: Mapped[str] = mapped_column(String(16), default="dark")
    default_timeframe: Mapped[str] = mapped_column(String(10), default="15m")
    notifications_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    browser_notifications: Mapped[bool] = mapped_column(Boolean, default=False)
    signal_weights_json: Mapped[dict] = mapped_column(JSON, default=dict)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class Watchlist(Base):
    __tablename__ = "watchlists"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class MarketSymbol(Base):
    __tablename__ = "market_symbols"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    symbol: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)
    exchange: Mapped[str] = mapped_column(String(16), default="NSE")
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    instrument_type: Mapped[str] = mapped_column(String(32), default="EQUITY")
    sector: Mapped[Optional[str]] = mapped_column(String(100))
    isin: Mapped[Optional[str]] = mapped_column(String(24))
    lot_size: Mapped[int] = mapped_column(Integer, default=1)
    tick_size: Mapped[float] = mapped_column(Numeric(10, 4), default=0.05)
    is_nifty50: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class WatchlistSymbol(Base):
    __tablename__ = "watchlist_symbols"
    __table_args__ = (UniqueConstraint("watchlist_id", "symbol_id"),)
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    watchlist_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("watchlists.id", ondelete="CASCADE"))
    symbol_id: Mapped[int] = mapped_column(Integer, ForeignKey("market_symbols.id", ondelete="CASCADE"))
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    added_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class MarketTick(Base):
    __tablename__ = "market_ticks"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    symbol: Mapped[str] = mapped_column(String(40), nullable=False)
    exchange: Mapped[str] = mapped_column(String(16), default="NSE")
    ltp: Mapped[float] = mapped_column(Numeric(14, 4), nullable=False)
    open_price: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    high_price: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    low_price: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    prev_close: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    volume: Mapped[Optional[int]] = mapped_column(BigInteger)
    vwap: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    bid_price: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    ask_price: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    market_depth_json: Mapped[Optional[dict]] = mapped_column(JSON)
    source: Mapped[str] = mapped_column(String(80), nullable=False)
    data_status: Mapped[str] = mapped_column(String(32), default="DELAYED_DATA")
    tick_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class MarketCandle(Base):
    __tablename__ = "market_candles"
    __table_args__ = (UniqueConstraint("symbol", "exchange", "timeframe", "candle_time"),)
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    symbol: Mapped[str] = mapped_column(String(40), nullable=False)
    exchange: Mapped[str] = mapped_column(String(16), default="NSE")
    timeframe: Mapped[str] = mapped_column(String(10), nullable=False)
    candle_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    open: Mapped[float] = mapped_column(Numeric(14, 4), nullable=False)
    high: Mapped[float] = mapped_column(Numeric(14, 4), nullable=False)
    low: Mapped[float] = mapped_column(Numeric(14, 4), nullable=False)
    close: Mapped[float] = mapped_column(Numeric(14, 4), nullable=False)
    volume: Mapped[Optional[int]] = mapped_column(BigInteger)
    vwap: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    source: Mapped[str] = mapped_column(String(80), nullable=False)
    data_status: Mapped[str] = mapped_column(String(32), default="HISTORICAL_DATA")


class MarketSnapshot(Base):
    __tablename__ = "market_snapshots"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    snapshot_type: Mapped[str] = mapped_column(String(40), nullable=False)
    payload_json: Mapped[dict] = mapped_column(JSON, nullable=False)
    source: Mapped[str] = mapped_column(String(80), nullable=False)
    data_status: Mapped[str] = mapped_column(String(32), nullable=False)
    captured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class TechnicalIndicator(Base):
    __tablename__ = "technical_indicators"
    __table_args__ = (UniqueConstraint("symbol", "timeframe", "candle_time"),)
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    symbol: Mapped[str] = mapped_column(String(40), nullable=False)
    timeframe: Mapped[str] = mapped_column(String(10), nullable=False)
    candle_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ema_9: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    ema_20: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    ema_50: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    ema_200: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    rsi_14: Mapped[Optional[float]] = mapped_column(Numeric(8, 4))
    macd: Mapped[Optional[float]] = mapped_column(Numeric(14, 6))
    macd_signal: Mapped[Optional[float]] = mapped_column(Numeric(14, 6))
    macd_hist: Mapped[Optional[float]] = mapped_column(Numeric(14, 6))
    vwap: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    atr_14: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    adx_14: Mapped[Optional[float]] = mapped_column(Numeric(8, 4))
    bb_upper: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    bb_middle: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    bb_lower: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    supertrend: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    supertrend_direction: Mapped[Optional[int]] = mapped_column(SmallInteger)
    volume_sma_20: Mapped[Optional[float]] = mapped_column(Numeric(18, 2))
    relative_volume: Mapped[Optional[float]] = mapped_column(Numeric(10, 4))
    obv: Mapped[Optional[float]] = mapped_column(Numeric(20, 2))
    computed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class AISignal(Base):
    __tablename__ = "ai_signals"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    symbol: Mapped[str] = mapped_column(String(40), nullable=False)
    direction: Mapped[str] = mapped_column(String(16), nullable=False)
    current_price: Mapped[float] = mapped_column(Numeric(14, 4), nullable=False)
    entry_zone_low: Mapped[float] = mapped_column(Numeric(14, 4), nullable=False)
    entry_zone_high: Mapped[float] = mapped_column(Numeric(14, 4), nullable=False)
    stop_loss: Mapped[float] = mapped_column(Numeric(14, 4), nullable=False)
    target_1: Mapped[float] = mapped_column(Numeric(14, 4), nullable=False)
    target_2: Mapped[float] = mapped_column(Numeric(14, 4), nullable=False)
    target_3: Mapped[float] = mapped_column(Numeric(14, 4), nullable=False)
    risk_reward_ratio: Mapped[float] = mapped_column(Numeric(8, 2), nullable=False)
    confidence_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False)
    confidence_type: Mapped[str] = mapped_column(String(32), default="RULE_BASED_SCORE")
    timeframe: Mapped[str] = mapped_column(String(10), nullable=False)
    generated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    technical_explanation: Mapped[str] = mapped_column(Text, nullable=False)
    invalidation_condition: Mapped[str] = mapped_column(Text, nullable=False)
    indicator_snapshot_json: Mapped[dict] = mapped_column(JSON, default=dict)
    data_source: Mapped[str] = mapped_column(String(80), nullable=False)
    data_status: Mapped[str] = mapped_column(String(32), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class SignalHistory(Base):
    __tablename__ = "signal_history"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    signal_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("ai_signals.id", ondelete="SET NULL"))
    symbol: Mapped[str] = mapped_column(String(40), nullable=False)
    direction: Mapped[str] = mapped_column(String(16), nullable=False)
    timeframe: Mapped[str] = mapped_column(String(10), nullable=False)
    entry_price: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    outcome_status: Mapped[str] = mapped_column(String(32), default="EXPIRED")
    exit_price: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    notes: Mapped[Optional[str]] = mapped_column(Text)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class MarketNews(Base):
    __tablename__ = "market_news"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    headline: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[str] = mapped_column(String(120), nullable=False)
    category: Mapped[str] = mapped_column(String(64), nullable=False)
    original_url: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    verified_status: Mapped[str] = mapped_column(String(24), default="UNVERIFIED")
    impact_sentiment: Mapped[str] = mapped_column(String(16), default="NEUTRAL")
    affected_sectors: Mapped[list] = mapped_column(JSON, default=list)
    potential_market_impact: Mapped[Optional[str]] = mapped_column(Text)
    gujarati_summary: Mapped[Optional[str]] = mapped_column(Text)
    ingested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class InstitutionalActivity(Base):
    __tablename__ = "institutional_activity"
    __table_args__ = (UniqueConstraint("trade_date", "segment", "source"),)
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    trade_date: Mapped[date] = mapped_column(Date, nullable=False)
    segment: Mapped[str] = mapped_column(String(40), nullable=False)
    buy_value_cr: Mapped[Optional[float]] = mapped_column(Numeric(14, 2))
    sell_value_cr: Mapped[Optional[float]] = mapped_column(Numeric(14, 2))
    net_value_cr: Mapped[Optional[float]] = mapped_column(Numeric(14, 2))
    data_classification: Mapped[str] = mapped_column(String(32), nullable=False)
    source: Mapped[str] = mapped_column(String(120), nullable=False)
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Strategy(Base):
    __tablename__ = "strategies"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    strategy_type: Mapped[str] = mapped_column(String(64), nullable=False)
    symbols_json: Mapped[list] = mapped_column(JSON, default=list)
    timeframe: Mapped[str] = mapped_column(String(10), default="15m")
    stop_loss_pct: Mapped[float] = mapped_column(Numeric(6, 3), default=1.0)
    target_pct: Mapped[float] = mapped_column(Numeric(6, 3), default=2.0)
    min_risk_reward: Mapped[float] = mapped_column(Numeric(6, 2), default=2.0)
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class StrategyCondition(Base):
    __tablename__ = "strategy_conditions"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    strategy_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("strategies.id", ondelete="CASCADE"))
    indicator_name: Mapped[str] = mapped_column(String(64), nullable=False)
    operator: Mapped[str] = mapped_column(String(24), nullable=False)
    threshold_value: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    params_json: Mapped[dict] = mapped_column(JSON, default=dict)
    weight: Mapped[float] = mapped_column(Numeric(6, 3), default=1.0)
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=True)


class BacktestRun(Base):
    __tablename__ = "backtest_runs"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    strategy_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("strategies.id", ondelete="SET NULL"))
    symbol: Mapped[str] = mapped_column(String(40), nullable=False)
    timeframe: Mapped[str] = mapped_column(String(10), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    initial_capital: Mapped[float] = mapped_column(Numeric(16, 2), nullable=False)
    data_source: Mapped[str] = mapped_column(String(120), nullable=False)
    total_trades: Mapped[int] = mapped_column(Integer, default=0)
    winning_trades: Mapped[int] = mapped_column(Integer, default=0)
    losing_trades: Mapped[int] = mapped_column(Integer, default=0)
    win_rate_pct: Mapped[float] = mapped_column(Numeric(6, 2), default=0)
    net_pnl: Mapped[float] = mapped_column(Numeric(16, 2), default=0)
    gross_profit: Mapped[float] = mapped_column(Numeric(16, 2), default=0)
    gross_loss: Mapped[float] = mapped_column(Numeric(16, 2), default=0)
    total_charges: Mapped[float] = mapped_column(Numeric(14, 2), default=0)
    max_drawdown_pct: Mapped[float] = mapped_column(Numeric(8, 2), default=0)
    profit_factor: Mapped[Optional[float]] = mapped_column(Numeric(10, 4))
    avg_risk_reward: Mapped[Optional[float]] = mapped_column(Numeric(8, 2))
    sharpe_ratio: Mapped[Optional[float]] = mapped_column(Numeric(10, 4))
    metrics_json: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class BacktestTrade(Base):
    __tablename__ = "backtest_trades"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    backtest_run_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("backtest_runs.id", ondelete="CASCADE"))
    symbol: Mapped[str] = mapped_column(String(40), nullable=False)
    side: Mapped[str] = mapped_column(String(10), nullable=False)
    entry_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    exit_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    entry_price: Mapped[float] = mapped_column(Numeric(14, 4), nullable=False)
    exit_price: Mapped[float] = mapped_column(Numeric(14, 4), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    gross_pnl: Mapped[float] = mapped_column(Numeric(16, 2), nullable=False)
    charges_inr: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    net_pnl: Mapped[float] = mapped_column(Numeric(16, 2), nullable=False)
    exit_reason: Mapped[str] = mapped_column(String(64), nullable=False)


class PaperPortfolio(Base):
    __tablename__ = "paper_portfolios"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    virtual_capital_inr: Mapped[float] = mapped_column(Numeric(16, 2), default=1000000.00)
    available_cash_inr: Mapped[float] = mapped_column(Numeric(16, 2), default=1000000.00)
    realized_pnl_inr: Mapped[float] = mapped_column(Numeric(16, 2), default=0.00)
    daily_loss_limit_inr: Mapped[float] = mapped_column(Numeric(14, 2), default=25000.00)
    max_risk_per_trade_pct: Mapped[float] = mapped_column(Numeric(5, 2), default=1.50)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class PaperTrade(Base):
    __tablename__ = "paper_trades"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    portfolio_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("paper_portfolios.id", ondelete="CASCADE"))
    symbol: Mapped[str] = mapped_column(String(40), nullable=False)
    side: Mapped[str] = mapped_column(String(10), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    entry_price: Mapped[float] = mapped_column(Numeric(14, 4), nullable=False)
    stop_loss: Mapped[float] = mapped_column(Numeric(14, 4), nullable=False)
    target_1: Mapped[float] = mapped_column(Numeric(14, 4), nullable=False)
    target_2: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    target_3: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    exit_price: Mapped[Optional[float]] = mapped_column(Numeric(14, 4))
    status: Mapped[str] = mapped_column(String(20), default="OPEN")
    realized_pnl_inr: Mapped[Optional[float]] = mapped_column(Numeric(16, 2))
    notes: Mapped[Optional[str]] = mapped_column(Text)
    opened_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    closed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))


class UserAlert(Base):
    __tablename__ = "user_alerts"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    symbol: Mapped[str] = mapped_column(String(40), nullable=False)
    alert_type: Mapped[str] = mapped_column(String(32), nullable=False)
    condition_json: Mapped[dict] = mapped_column(JSON, nullable=False)
    channel: Mapped[str] = mapped_column(String(24), default="IN_APP")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    last_triggered_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Notification(Base):
    __tablename__ = "notifications"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    alert_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("user_alerts.id", ondelete="SET NULL"))
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[str] = mapped_column(String(16), default="INFO")
    is_read: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"))
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    resource: Mapped[str] = mapped_column(String(120), nullable=False)
    ip_address: Mapped[Optional[str]] = mapped_column(String(64))
    user_agent: Mapped[Optional[str]] = mapped_column(Text)
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class DataProviderStatus(Base):
    __tablename__ = "data_provider_status"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    provider_name: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    provider_type: Mapped[str] = mapped_column(String(40), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    data_freshness: Mapped[str] = mapped_column(String(32), nullable=False)
    last_heartbeat_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    last_error: Mapped[Optional[str]] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
