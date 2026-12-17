"""Optional Broker Market-Data-Only Adapter.

SAFETY GUARANTEE: This adapter reads market quotes/candles ONLY.
Order placement, modification, and cancellation are NOT implemented and
permanently disabled in NextGen Market AI.
"""
from __future__ import annotations

from typing import Any, Dict, List

from app.core.config import settings
from app.providers.base import MarketDataProvider, now_ist_iso
from app.schemas.schemas import CandlesResponse, DataStatus, MarketQuote, Timeframe


class OptionalBrokerMarketDataAdapter(MarketDataProvider):
    provider_type = "OPTIONAL_BROKER_READ_ONLY"
    ORDER_EXECUTION_SUPPORTED = False

    def __init__(self) -> None:
        self.name = settings.optional_broker_name or "optional_broker_unconfigured"
        self._configured = bool(settings.optional_broker_name and settings.optional_broker_api_key)

    async def get_quote(self, symbol: str, exchange: str = "NSE") -> MarketQuote:
        return MarketQuote(
            symbol=symbol.upper(),
            exchange=exchange,
            timestamp=now_ist_iso(),
            source=self.name,
            data_status=DataStatus.DATA_UNAVAILABLE,
            message="DATA UNAVAILABLE: Optional broker adapter is read-only and requires vendor SDK wiring.",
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
            message="DATA UNAVAILABLE: Optional broker historical adapter is not wired.",
        )

    async def get_indices(self) -> List[MarketQuote]:
        return [await self.get_quote("NIFTY 50"), await self.get_quote("NIFTY BANK")]

    async def get_option_chain(self, symbol: str) -> Dict[str, Any]:
        return {
            "symbol": symbol.upper(),
            "strikes": [],
            "source": self.name,
            "data_status": DataStatus.DATA_UNAVAILABLE.value,
            "timestamp": now_ist_iso(),
            "message": "DATA UNAVAILABLE: Optional broker adapter does not have an active option-chain session.",
        }

    def health(self) -> Dict[str, Any]:
        return {
            "provider_name": self.name,
            "provider_type": self.provider_type,
            "status": "DISCONNECTED" if self._configured else "UNCONFIGURED",
            "data_freshness": DataStatus.DATA_UNAVAILABLE.value,
            "order_execution_supported": False,
            "last_heartbeat_at": now_ist_iso(),
        }
