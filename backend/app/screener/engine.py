"""Dynamic NSE Stock Screener Engine supporting all 14 built-in filters + custom conditions."""
from __future__ import annotations

from typing import Any, Dict, List, Optional
import pandas as pd

from app.indicators.engine import compute_all_indicators

SUPPORTED_FILTERS = [
    "top_gainers",
    "top_losers",
    "volume_breakout",
    "rsi_breakout",
    "ema_crossover",
    "macd_crossover",
    "vwap_breakout",
    "supertrend_bullish",
    "supertrend_bearish",
    "high_relative_volume",
    "near_52w_high",
    "near_52w_low",
    "breakout_candidates",
    "breakdown_candidates",
]


def evaluate_stock_for_screener(
    symbol: str,
    df: pd.DataFrame,
    sector: Optional[str] = None,
    week_52_high: Optional[float] = None,
    week_52_low: Optional[float] = None,
) -> Optional[Dict[str, Any]]:
    if df.empty or len(df) < 25:
        return None
    enriched = compute_all_indicators(df)
    last = enriched.iloc[-1]
    prev = enriched.iloc[-2]

    close = float(last["close"])
    prev_close = float(prev["close"])
    pct_change = round(((close - prev_close) / prev_close) * 100.0, 2) if prev_close else 0.0

    rvol = float(last["relative_volume"]) if pd.notna(last.get("relative_volume")) else None
    rsi = float(last["rsi_14"]) if pd.notna(last.get("rsi_14")) else None
    vwap = float(last["vwap"]) if pd.notna(last.get("vwap")) else None
    st_dir = int(last["supertrend_direction"]) if pd.notna(last.get("supertrend_direction")) else 0

    rolling_20_high = float(enriched["high"].iloc[-21:-1].max())
    rolling_20_low = float(enriched["low"].iloc[-21:-1].min())

    flags: Dict[str, bool] = {
        "top_gainers": pct_change > 0,
        "top_losers": pct_change < 0,
        "volume_breakout": bool(rvol is not None and rvol >= 2.0),
        "rsi_breakout": bool(rsi is not None and rsi >= 60.0 and float(prev["rsi_14"]) < 60.0) if pd.notna(prev.get("rsi_14")) else False,
        "ema_crossover": bool(last["ema_9"] > last["ema_20"] and prev["ema_9"] <= prev["ema_20"]),
        "macd_crossover": bool(last["macd"] > last["macd_signal"] and prev["macd"] <= prev["macd_signal"]),
        "vwap_breakout": bool(vwap is not None and close > vwap and prev_close <= float(prev["vwap"])) if pd.notna(prev.get("vwap")) else False,
        "supertrend_bullish": st_dir == 1,
        "supertrend_bearish": st_dir == -1,
        "high_relative_volume": bool(rvol is not None and rvol >= 1.5),
        "near_52w_high": bool(week_52_high and close >= week_52_high * 0.95),
        "near_52w_low": bool(week_52_low and close <= week_52_low * 1.05),
        "breakout_candidates": close > rolling_20_high,
        "breakdown_candidates": close < rolling_20_low,
    }

    return {
        "symbol": symbol.upper(),
        "sector": sector,
        "close": round(close, 2),
        "percentage_change": pct_change,
        "volume": int(last["volume"]) if ("volume" in last and pd.notna(last["volume"])) else None,
        "relative_volume": round(rvol, 2) if rvol is not None else None,
        "rsi_14": round(rsi, 2) if rsi is not None else None,
        "supertrend_direction": st_dir,
        "matched_filters": [k for k, v in flags.items() if v],
        "flags": flags,
    }


def filter_and_sort_screener(
    rows: List[Dict[str, Any]],
    filter_name: Optional[str] = None,
    search: Optional[str] = None,
    sort_by: str = "percentage_change",
    descending: bool = True,
) -> List[Dict[str, Any]]:
    result = rows
    if search:
        q = search.strip().upper()
        result = [r for r in result if q in r["symbol"].upper()]
    if filter_name:
        result = [r for r in result if r["flags"].get(filter_name, False)]
    if filter_name == "top_losers":
        descending = False
    result.sort(key=lambda r: (r.get(sort_by) is None, r.get(sort_by) or 0.0), reverse=descending)
    return result
