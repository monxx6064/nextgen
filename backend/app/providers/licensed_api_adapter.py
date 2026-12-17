"""Licensed Third-Party Market Data API Adapter (e.g., TrueData, GlobalDatafeeds, NSE Authorized Vendors)."""
from __future__ import annotations

from typing import Any, Dict, List
import httpx

from app.core.config import settings
from app.providers.base import MarketDataProvider, now_ist_iso
from app.schemas.schemas import CandlesResponse, DataStatus, MarketQuote, OHLCVCandle, Timeframe


class LicensedThirdPartyAdapter(MarketDataProvider):
    provider_type = "LICENSED_THIRD_PARTY_API"

    def __init__(
        self,
        provider_name: str | None = None,
        base_url: str | None = None,
        api_key: str | None = None,
    ) -> None:
        self.name = provider_name or settings.licensed_provider_name or "licensed_third_party_api"
        self.base_url = (base_url or settings.licensed_provider_base_url).rstrip("/")
        self.api_key = api_key or settings.licensed_provider_api_key

    def _is_configured(self) -> bool:
        return bool(self.base_url and self.api_key)

    def _headers(self) -> Dict[str, str]:
        return {"Authorization": f"Bearer {self.api_key}", "Accept": "application/json"}

    async def get_quote(self, symbol: str, exchange: str = "NSE") -> MarketQuote:
        if not self._is_configured():
            return MarketQuote(
                symbol=symbol.upper(),
                exchange=exchange,
                timestamp=now_ist_iso(),
                source=self.name,
                data_status=DataStatus.DATA_UNAVAILABLE,
                message="DATA UNAVAILABLE: Set LICENSED_PROVIDER_BASE_URL and LICENSED_PROVIDER_API_KEY.",
            )
        try:
            async with httpx.AsyncClient(timeout=8.0, headers=self._headers()) as client:
                r = await client.get(f"{self.base_url}/quote", params={"symbol": symbol.upper(), "exchange": exchange})
                r.raise_for_status()
                d = r.json()
                return MarketQuote(
                    symbol=symbol.upper(),
                    exchange=exchange,
                    ltp=d.get("ltp"),
                    open=d.get("open"),
                    high=d.get("high"),
                    low=d.get("low"),
                    previous_close=d.get("previous_close"),
                    change=d.get("change"),
                    percentage_change=d.get("percentage_change"),
                    volume=d.get("volume"),  # Preserve None if missing
                    average_volume=d.get("average_volume"),
                    vwap=d.get("vwap"),
                    bid=d.get("bid"),
                    ask=d.get("ask"),
                    timestamp=d.get("timestamp") or now_ist_iso(),
                    source=self.name,
                    data_status=DataStatus.LIVE,
                )
        except Exception as exc:
            return MarketQuote(
                symbol=symbol.upper(),
                exchange=exchange,
                timestamp=now_ist_iso(),
                source=self.name,
                data_status=DataStatus.DATA_UNAVAILABLE,
                message=f"DATA UNAVAILABLE: Licensed feed request failed ({type(exc).__name__}).",
            )

    async def get_candles(
        self, symbol: str, timeframe: Timeframe = "15m", limit: int = 200, exchange: str = "NSE"
    ) -> CandlesResponse:
        if not self._is_configured():
            return CandlesResponse(
                symbol=symbol.upper(),
                exchange=exchange,
                timeframe=timeframe,
                source=self.name,
                data_status=DataStatus.DATA_UNAVAILABLE,
                candles=[],
                timestamp=now_ist_iso(),
                message="DATA UNAVAILABLE: Licensed provider not configured.",
            )
        try:
            async with httpx.AsyncClient(timeout=10.0, headers=self._headers()) as client:
                r = await client.get(
                    f"{self.base_url}/candles",
                    params={"symbol": symbol.upper(), "timeframe": timeframe, "limit": limit, "exchange": exchange},
                )
                r.raise_for_status()
                rows = r.json().get("candles", [])
                candles = [OHLCVCandle(**row) for row in rows]
                return CandlesResponse(
                    symbol=symbol.upper(),
                    exchange=exchange,
                    timeframe=timeframe,
                    source=self.name,
                    data_status=DataStatus.LIVE,
                    candles=candles,
                    timestamp=now_ist_iso(),
                )
        except Exception as exc:
            return CandlesResponse(
                symbol=symbol.upper(),
                exchange=exchange,
                timeframe=timeframe,
                source=self.name,
                data_status=DataStatus.DATA_UNAVAILABLE,
                candles=[],
                timestamp=now_ist_iso(),
                message=f"DATA UNAVAILABLE: {type(exc).__name__}",
            )

    async def get_indices(self) -> List[MarketQuote]:
        indices = ["NIFTY 50", "NIFTY BANK", "NIFTY FIN SERVICE", "NIFTY MIDCAP 100", "INDIA VIX"]
        return [await self.get_quote(idx, "NSE") for idx in indices]

    async def get_option_chain(self, symbol: str) -> Dict[str, Any]:
        if not self._is_configured():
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
                "message": "DATA UNAVAILABLE: Licensed option-chain provider not configured.",
            }
        try:
            async with httpx.AsyncClient(timeout=10.0, headers=self._headers()) as client:
                r = await client.get(f"{self.base_url}/options/chain", params={"symbol": symbol.upper()})
                r.raise_for_status()
                payload = r.json()
                payload["source"] = self.name
                payload["data_status"] = DataStatus.LIVE.value
                payload["timestamp"] = payload.get("timestamp") or now_ist_iso()
                return payload
        except Exception as exc:
            return {
                "symbol": symbol.upper(),
                "exchange": "NSE",
                "strikes": [],
                "source": self.name,
                "data_status": DataStatus.DATA_UNAVAILABLE.value,
                "timestamp": now_ist_iso(),
                "message": f"DATA UNAVAILABLE: {type(exc).__name__}",
            }

    def health(self) -> Dict[str, Any]:
        configured = self._is_configured()
        return {
            "provider_name": self.name,
            "provider_type": self.provider_type,
            "status": "CONNECTED" if configured else "UNCONFIGURED",
            "data_freshness": DataStatus.LIVE.value if configured else DataStatus.DATA_UNAVAILABLE.value,
            "last_heartbeat_at": now_ist_iso(),
        }
