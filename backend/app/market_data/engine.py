"""Live Market Data Engine: validation, duplicate tick prevention, Redis cache, candle aggregation."""
from __future__ import annotations

import json
import time
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
import pandas as pd

from app.core.config import settings
from app.schemas.schemas import OHLCVCandle, Timeframe

TIMEFRAME_TO_PANDAS: Dict[str, str] = {
    "1m": "1min",
    "3m": "3min",
    "5m": "5min",
    "15m": "15min",
    "30m": "30min",
    "1h": "1h",
    "1d": "1D",
}


class CacheClient:
    """Redis-backed cache with automatic in-memory TTL fallback."""

    def __init__(self, redis_url: str | None = None) -> None:
        self._memory: Dict[str, Tuple[float, str]] = {}
        self._redis = None
        try:
            import redis  # type: ignore

            client = redis.Redis.from_url(redis_url or settings.redis_url, decode_responses=True, socket_connect_timeout=1)
            client.ping()
            self._redis = client
        except Exception:
            self._redis = None

    def set_json(self, key: str, value: Any, ttl_seconds: int = 30) -> None:
        encoded = json.dumps(value)
        if self._redis is not None:
            try:
                self._redis.setex(key, ttl_seconds, encoded)
                return
            except Exception:
                pass
        self._memory[key] = (time.monotonic() + ttl_seconds, encoded)

    def get_json(self, key: str) -> Optional[Any]:
        if self._redis is not None:
            try:
                raw = self._redis.get(key)
                return json.loads(raw) if raw else None
            except Exception:
                pass
        item = self._memory.get(key)
        if not item:
            return None
        expires_at, encoded = item
        if time.monotonic() > expires_at:
            self._memory.pop(key, None)
            return None
        return json.loads(encoded)


class TickProcessor:
    """Validates incoming ticks and prevents duplicate tick ingestion."""

    def __init__(self) -> None:
        self._last_seen: Dict[str, Tuple[str, float, Optional[int]]] = {}

    def validate_and_deduplicate(self, tick: Dict[str, Any]) -> Tuple[bool, str]:
        symbol = str(tick.get("symbol", "")).strip().upper()
        ltp = tick.get("ltp")
        ts = tick.get("timestamp")
        volume = tick.get("volume")

        if not symbol:
            return False, "Missing symbol"
        if ltp is None or float(ltp) <= 0:
            return False, "Invalid LTP"
        if not ts:
            return False, "Missing timestamp"
        if volume is not None and int(volume) < 0:
            return False, "Negative volume"

        sig = (str(ts), float(ltp), int(volume) if volume is not None else None)
        if self._last_seen.get(symbol) == sig:
            return False, "Duplicate tick"
        self._last_seen[symbol] = sig
        return True, "OK"


def aggregate_candles(candles: List[OHLCVCandle], target_timeframe: Timeframe) -> List[OHLCVCandle]:
    """Aggregate lower-timeframe OHLCV candles into 1m/3m/5m/15m/30m/1h/1d bars.

    Preserves missing volume as None (never coerces missing volume to 0).
    """
    if not candles:
        return []
    rule = TIMEFRAME_TO_PANDAS[target_timeframe]
    rows = [
        {
            "timestamp": pd.to_datetime(c.timestamp),
            "open": c.open,
            "high": c.high,
            "low": c.low,
            "close": c.close,
            "volume": c.volume,
        }
        for c in candles
    ]
    df = pd.DataFrame(rows).set_index("timestamp").sort_index()
    has_any_vol = df["volume"].notna().any()

    agg_spec: Dict[str, Any] = {
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
    }
    resampled = df.resample(rule).agg(agg_spec).dropna(subset=["open", "high", "low", "close"])

    if has_any_vol:
        # min_count=1 ensures all-NaN windows stay NaN rather than becoming 0
        vol_sum = df["volume"].resample(rule).sum(min_count=1)
        resampled["volume"] = vol_sum.reindex(resampled.index)
    else:
        resampled["volume"] = None

    out: List[OHLCVCandle] = []
    for ts, r in resampled.iterrows():
        vol = int(r["volume"]) if pd.notna(r["volume"]) else None
        out.append(
            OHLCVCandle(
                timestamp=ts.isoformat(),
                open=round(float(r["open"]), 4),
                high=round(float(r["high"]), 4),
                low=round(float(r["low"]), 4),
                close=round(float(r["close"]), 4),
                volume=vol,
            )
        )
    return out


cache_client = CacheClient()
tick_processor = TickProcessor()
