"""NSE Public/Delayed Data Adapter (respects rate limits, never fabricates quotes)."""
from __future__ import annotations

from typing import Any, Dict, List
import httpx

from app.providers.base import MarketDataProvider, now_ist_iso
from app.schemas.schemas import CandlesResponse, DataStatus, MarketQuote, Timeframe


class NSEDataProviderAdapter(MarketDataProvider):
    name = "nse_delayed_adapter"
    provider_type = "NSE_PUBLIC_DELAYED"

    def __init__(self, timeout_seconds: float = 8.0) -> None:
        self.timeout_seconds = timeout_seconds
        self._headers = {
            "User-Agent": "NextGenMarketAI/1.0 (+https://localhost)",
            "Accept": "application/json",
        }

    async def get_quote(self, symbol: str, exchange: str = "NSE") -> MarketQuote:
        # NSE public endpoints require session cookies and carry delay/rate-limit constraints.
        # In offline or unverified environments, fail closed with DATA_UNAVAILABLE.
        try:
            async with httpx.AsyncClient(timeout=self.timeout_seconds, headers=self._headers) as client:
                await client.get("https://www.nseindia.com")
                resp = await client.get(f"https://www.nseindia.com/api/quote-equity?symbol={symbol.upper()}")
                if resp.status_code != 200:
                    raise RuntimeError(f"HTTP {resp.status_code}")
                data = resp.json()
                pinfo = data.get("priceInfo") or {}
                ltp = pinfo.get("lastPrice")
                if ltp is None:
                    raise RuntimeError("Missing lastPrice in NSE payload")
                intra = pinfo.get("intraDayHighLow") or {}
                return MarketQuote(
                    symbol=symbol.upper(),
                    exchange="NSE",
                    ltp=float(ltp),
                    open=float(pinfo["open"]) if pinfo.get("open") is not None else None,
                    high=float(intra["max"]) if intra.get("max") is not None else None,
                    low=float(intra["min"]) if intra.get("min") is not None else None,
                    previous_close=float(pinfo["previousClose"]) if pinfo.get("previousClose") is not None else None,
                    change=float(pinfo["change"]) if pinfo.get("change") is not None else None,
                    percentage_change=float(pinfo["pChange"]) if pinfo.get("pChange") is not None else None,
                    vwap=float(pinfo["vwap"]) if pinfo.get("vwap") is not None else None,
                    volume=None,  # Never fabricate or coerce missing volume to 0
                    timestamp=now_ist_iso(),
                    source=self.name,
                    data_status=DataStatus.DELAYED_DATA,
                )
        except Exception as exc:
            return MarketQuote(
                symbol=symbol.upper(),
                exchange=exchange,
                timestamp=now_ist_iso(),
                source=self.name,
                data_status=DataStatus.DATA_UNAVAILABLE,
                message=f"DATA UNAVAILABLE from NSE adapter ({type(exc).__name__}). Use a licensed data feed for reliable live quotes.",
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
            message="DATA UNAVAILABLE: Intraday OHLCV candles require a licensed market data vendor or historical dataset.",
        )

    async def get_indices(self) -> List[MarketQuote]:
        indices = ["NIFTY 50", "NIFTY BANK", "NIFTY FIN SERVICE", "NIFTY MIDCAP 100", "INDIA VIX"]
        return [
            MarketQuote(
                symbol=idx,
                exchange="NSE",
                timestamp=now_ist_iso(),
                source=self.name,
                data_status=DataStatus.DATA_UNAVAILABLE,
                message="DATA UNAVAILABLE: Connect a licensed market data feed for live NSE indices.",
            )
            for idx in indices
        ]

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
            "message": "DATA UNAVAILABLE: Option chain requires a licensed NSE F&O data feed.",
        }

    def health(self) -> Dict[str, Any]:
        return {
            "provider_name": self.name,
            "provider_type": self.provider_type,
            "status": "DEGRADED",
            "data_freshness": DataStatus.DELAYED_DATA.value,
            "last_heartbeat_at": now_ist_iso(),
        }
