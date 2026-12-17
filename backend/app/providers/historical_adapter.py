"""Historical CSV Data Adapter for verified offline NSE OHLCV files."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd

from app.providers.base import MarketDataProvider, now_ist_iso
from app.schemas.schemas import CandlesResponse, DataStatus, MarketQuote, OHLCVCandle, Timeframe


class HistoricalCSVAdapter(MarketDataProvider):
    name = "historical_csv_adapter"
    provider_type = "HISTORICAL_FILE"

    def __init__(self, data_dir: str) -> None:
        self.data_dir = Path(data_dir) if data_dir else None

    def _find_csv(self, symbol: str, timeframe: str) -> Optional[Path]:
        if not self.data_dir or not self.data_dir.exists():
            return None
        safe = symbol.upper().replace(" ", "_")
        for candidate in [
            self.data_dir / f"{safe}_{timeframe}.csv",
            self.data_dir / f"{safe}.csv",
        ]:
            if candidate.exists():
                return candidate
        return None

    async def get_quote(self, symbol: str, exchange: str = "NSE") -> MarketQuote:
        candles_resp = await self.get_candles(symbol, timeframe="1d", limit=2, exchange=exchange)
        if not candles_resp.candles:
            return MarketQuote(
                symbol=symbol.upper(),
                exchange=exchange,
                timestamp=now_ist_iso(),
                source=self.name,
                data_status=DataStatus.DATA_UNAVAILABLE,
                message="DATA UNAVAILABLE: No historical CSV file found for symbol.",
            )
        latest = candles_resp.candles[-1]
        prev = candles_resp.candles[-2].close if len(candles_resp.candles) >= 2 else None
        change = round(latest.close - prev, 4) if prev is not None else None
        pct = round((change / prev) * 100.0, 2) if (change is not None and prev) else None
        return MarketQuote(
            symbol=symbol.upper(),
            exchange=exchange,
            ltp=latest.close,
            open=latest.open,
            high=latest.high,
            low=latest.low,
            previous_close=prev,
            change=change,
            percentage_change=pct,
            volume=latest.volume,
            vwap=latest.vwap,
            timestamp=latest.timestamp,
            source=self.name,
            data_status=DataStatus.HISTORICAL_DATA,
            message="HISTORICAL DATA: Loaded from local verified CSV dataset.",
        )

    async def get_candles(
        self, symbol: str, timeframe: Timeframe = "15m", limit: int = 200, exchange: str = "NSE"
    ) -> CandlesResponse:
        csv_path = self._find_csv(symbol, timeframe)
        if not csv_path:
            return CandlesResponse(
                symbol=symbol.upper(),
                exchange=exchange,
                timeframe=timeframe,
                source=self.name,
                data_status=DataStatus.DATA_UNAVAILABLE,
                candles=[],
                timestamp=now_ist_iso(),
                message=f"DATA UNAVAILABLE: CSV not found for {symbol.upper()} ({timeframe}).",
            )
        df = pd.read_csv(csv_path).tail(limit)
        candles: List[OHLCVCandle] = []
        for _, row in df.iterrows():
            vol_val = None
            if "volume" in df.columns and pd.notna(row["volume"]):
                vol_val = int(row["volume"])
            candles.append(
                OHLCVCandle(
                    timestamp=str(row["timestamp"]),
                    open=float(row["open"]),
                    high=float(row["high"]),
                    low=float(row["low"]),
                    close=float(row["close"]),
                    volume=vol_val,
                    vwap=float(row["vwap"]) if "vwap" in df.columns and pd.notna(row["vwap"]) else None,
                )
            )
        return CandlesResponse(
            symbol=symbol.upper(),
            exchange=exchange,
            timeframe=timeframe,
            source=f"{self.name}:{csv_path.name}",
            data_status=DataStatus.HISTORICAL_DATA,
            candles=candles,
            timestamp=now_ist_iso(),
        )

    async def get_indices(self) -> List[MarketQuote]:
        return [
            await self.get_quote(idx, "NSE")
            for idx in ["NIFTY 50", "NIFTY BANK", "NIFTY FIN SERVICE", "NIFTY MIDCAP 100", "INDIA VIX"]
        ]

    async def get_option_chain(self, symbol: str) -> Dict[str, Any]:
        return {
            "symbol": symbol.upper(),
            "strikes": [],
            "source": self.name,
            "data_status": DataStatus.DATA_UNAVAILABLE.value,
            "timestamp": now_ist_iso(),
            "message": "DATA UNAVAILABLE: Historical CSV adapter does not provide live option chains.",
        }

    def health(self) -> Dict[str, Any]:
        ok = bool(self.data_dir and self.data_dir.exists())
        return {
            "provider_name": self.name,
            "provider_type": self.provider_type,
            "status": "CONNECTED" if ok else "UNCONFIGURED",
            "data_freshness": DataStatus.HISTORICAL_DATA.value if ok else DataStatus.DATA_UNAVAILABLE.value,
            "last_heartbeat_at": now_ist_iso(),
        }
