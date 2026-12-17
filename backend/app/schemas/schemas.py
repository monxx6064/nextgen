from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class DataStatus(str, Enum):
    LIVE = "LIVE"
    DELAYED_DATA = "DELAYED_DATA"
    HISTORICAL_DATA = "HISTORICAL_DATA"
    DEMO_DATA = "DEMO_DATA"
    DATA_UNAVAILABLE = "DATA_UNAVAILABLE"


class SignalDirection(str, Enum):
    STRONG_BUY = "STRONG BUY"
    BUY = "BUY"
    HOLD = "HOLD"
    SELL = "SELL"
    STRONG_SELL = "STRONG SELL"


Timeframe = Literal["1m", "3m", "5m", "15m", "30m", "1h", "1d"]


# --- Auth ---
class RegisterRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=255)
    full_name: str = Field(..., min_length=2, max_length=150)
    password: str = Field(..., min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: str
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in_seconds: int


class UserProfile(BaseModel):
    id: str
    email: str
    full_name: str
    role: str
    language: str = "en"
    theme: str = "dark"


# --- Market Data ---
class MarketDepthLevel(BaseModel):
    price: float
    quantity: int
    orders: Optional[int] = None


class MarketDepth(BaseModel):
    bids: List[MarketDepthLevel] = Field(default_factory=list)
    asks: List[MarketDepthLevel] = Field(default_factory=list)


class MarketQuote(BaseModel):
    symbol: str
    exchange: str = "NSE"
    ltp: Optional[float] = None
    open: Optional[float] = None
    high: Optional[float] = None
    low: Optional[float] = None
    previous_close: Optional[float] = None
    change: Optional[float] = None
    percentage_change: Optional[float] = None
    volume: Optional[int] = None
    average_volume: Optional[float] = None
    vwap: Optional[float] = None
    bid: Optional[float] = None
    ask: Optional[float] = None
    market_depth: Optional[MarketDepth] = None
    timestamp: Optional[str] = None
    source: str
    data_status: DataStatus
    message: Optional[str] = None


class OHLCVCandle(BaseModel):
    timestamp: str
    open: float
    high: float
    low: float
    close: float
    volume: Optional[int] = None
    vwap: Optional[float] = None


class CandlesResponse(BaseModel):
    symbol: str
    exchange: str = "NSE"
    timeframe: Timeframe
    source: str
    data_status: DataStatus
    candles: List[OHLCVCandle] = Field(default_factory=list)
    timestamp: str
    message: Optional[str] = None


# --- Signals ---
class SignalItem(BaseModel):
    id: str
    symbol: str
    direction: SignalDirection
    current_price: float
    entry_zone: List[float]
    stop_loss: float
    target_1: float
    target_2: float
    target_3: float
    risk_to_reward_ratio: float
    confidence_score: float
    confidence_label: str = "RULE_BASED_SCORE"
    timeframe: Timeframe
    generated_at: str
    expires_at: str
    technical_explanation: str
    invalidation_condition: str
    indicators: Dict[str, Any] = Field(default_factory=dict)
    source: str
    data_status: DataStatus


# --- Strategies ---
class StrategyConditionIn(BaseModel):
    indicator_name: str
    operator: str
    threshold_value: Optional[float] = None
    params: Dict[str, Any] = Field(default_factory=dict)
    weight: float = 1.0
    is_enabled: bool = True


class StrategyCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    strategy_type: Literal[
        "OPENING_RANGE_BREAKOUT",
        "EMA_CROSSOVER",
        "VWAP_BREAKOUT",
        "RSI_REVERSAL",
        "SUPERTREND",
        "MACD_MOMENTUM",
        "VOLUME_BREAKOUT",
        "MULTI_INDICATOR_CONFIRMATION",
    ]
    symbols: List[str] = Field(default_factory=lambda: ["NIFTY 50"])
    timeframe: Timeframe = "15m"
    stop_loss_pct: float = Field(1.0, gt=0, le=20)
    target_pct: float = Field(2.0, gt=0, le=50)
    min_risk_reward: float = Field(1.5, gt=0, le=20)
    conditions: List[StrategyConditionIn] = Field(default_factory=list)
    is_enabled: bool = True


# --- Backtesting ---
class BacktestRunRequest(BaseModel):
    symbol: str
    strategy_type: str = "EMA_CROSSOVER"
    timeframe: Timeframe = "1d"
    initial_capital_inr: float = Field(500000.0, gt=0)
    stop_loss_pct: float = Field(1.5, gt=0, le=20)
    target_pct: float = Field(3.0, gt=0, le=50)
    slippage_bps: float = Field(5.0, ge=0, le=100)
    segment: Literal["EQUITY_INTRADAY", "EQUITY_DELIVERY"] = "EQUITY_INTRADAY"
    candles: Optional[List[OHLCVCandle]] = None
    data_source: str = "USER_SUPPLIED_HISTORICAL"


# --- Paper Portfolio ---
class PaperTradeCreateRequest(BaseModel):
    symbol: str
    side: Literal["BUY", "SELL"]
    quantity: int = Field(..., gt=0)
    entry_price: float = Field(..., gt=0)
    stop_loss: float = Field(..., gt=0)
    target_1: float = Field(..., gt=0)
    target_2: Optional[float] = None
    target_3: Optional[float] = None
    notes: Optional[str] = None


# --- Alerts ---
class AlertCreateRequest(BaseModel):
    symbol: str
    alert_type: Literal["SIGNAL", "PRICE", "VOLUME", "BREAKOUT", "STOP_LOSS", "TARGET_HIT"]
    condition: Dict[str, Any]
    channel: Literal["IN_APP", "BROWSER", "BOTH"] = "IN_APP"
