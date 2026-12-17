"""Provider-independent Market Data Provider interface.

STRICT RULE: Implementations MUST NEVER fabricate live prices, volume, OHLC,
market depth, or option-chain values. When a provider is not configured or
unreachable, return explicit DATA_UNAVAILABLE status with timestamp and source.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List, Optional

from app.schemas.schemas import CandlesResponse, DataStatus, MarketQuote, Timeframe

IST = timezone(timedelta(hours=5, minutes=30))


def now_ist_iso() -> str:
    return datetime.now(IST).isoformat()


class MarketDataProvider(ABC):
    name: str = "unconfigured"
    provider_type: str = "NONE"

    @abstractmethod
    async def get_quote(self, symbol: str, exchange: str = "NSE") -> MarketQuote:
        raise NotImplementedError

    @abstractmethod
    async def get_candles(
        self, symbol: str, timeframe: Timeframe = "15m", limit: int = 200, exchange: str = "NSE"
    ) -> CandlesResponse:
        raise NotImplementedError

    @abstractmethod
    async def get_indices(self) -> List[MarketQuote]:
        raise NotImplementedError

    @abstractmethod
    async def get_option_chain(self, symbol: str) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def health(self) -> Dict[str, Any]:
        raise NotImplementedError


class UnconfiguredProvider(MarketDataProvider):
    """Safe default provider when no licensed market data feed is connected."""

    name = "no_provider_configured"
    provider_type = "NONE"

    CORE_INDICES = [
        "NIFTY 50",
        "NIFTY BANK",
        "NIFTY FIN SERVICE",
        "NIFTY MIDCAP 100",
        "INDIA VIX",
    ]

    async def get_quote(self, symbol: str, exchange: str = "NSE") -> MarketQuote:
        return MarketQuote(
            symbol=symbol.upper(),
            exchange=exchange,
            timestamp=now_ist_iso(),
            source=self.name,
            data_status=DataStatus.DATA_UNAVAILABLE,
            message="DATA UNAVAILABLE: No licensed market data provider is configured. Configure MARKET_DATA_PROVIDER in .env.",
        )

    async def get_candles(
        self, symbol: str, timeframe: Timeframe = "15m", limit: int = 200, exchange: str = "NSE"
    ) -> CandlesResponse:
        return CandlesResponse(
            symbol=symbol.upper(),
            exchange=exchange,
            timeframe=timeframe,
            source=self.name,
            data_status=DataStatus.DATA_UNAVAILABLE,
            candles=[],
            timestamp=now_ist_iso(),
            message="DATA UNAVAILABLE: Connect a licensed market data feed or load historical CSV data.",
        )

    async def get_indices(self) -> List[MarketQuote]:
        return [await self.get_quote(idx, "NSE") for idx in self.CORE_INDICES]

    async def get_option_chain(self, symbol: str) -> Dict[str, Any]:
        return {
            "symbol": symbol.upper(),
            "exchange": "NSE",
            "expiry": None,
            "underlying_price": None,
            "pcr": None,
            "max_pain": None,
            "strikes": [],
            "source": self.name,
            "data_status": DataStatus.DATA_UNAVAILABLE.value,
            "timestamp": now_ist_iso(),
            "message": "DATA UNAVAILABLE: Options chain requires a licensed and verified NSE derivatives data provider.",
        }

    def health(self) -> Dict[str, Any]:
        return {
            "provider_name": self.name,
            "provider_type": self.provider_type,
            "status": "UNCONFIGURED",
            "data_freshness": DataStatus.DATA_UNAVAILABLE.value,
            "last_heartbeat_at": now_ist_iso(),
        }
