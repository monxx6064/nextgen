"""Quantitative Technical Indicator Engine for NSE Equities & Indices.

Computes:
- EMA 9, EMA 20, EMA 50, EMA 200
- RSI 14 (Wilder smoothing)
- MACD (12, 26, 9)
- VWAP (missing volume safe)
- ATR 14
- ADX 14 (+DI, -DI)
- Bollinger Bands (20, 2)
- Supertrend (10, 3)
- Volume SMA 20 & Relative Volume (RVOL) — NEVER treats missing volume as zero
- OBV & Accumulation/Distribution
- Pivot Points, CPR (Central Pivot Range), Previous Day High/Low, Opening Range Breakout
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd


def _ema(series: pd.Series, period: int) -> pd.Series:
    return series.ewm(span=period, adjust=False).mean()


def compute_rsi(close: pd.Series, period: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0.0)
    loss = -delta.clip(upper=0.0)
    avg_gain = gain.ewm(alpha=1.0 / period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1.0 / period, min_periods=period, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0.0, np.nan)
    rsi = 100.0 - (100.0 / (1.0 + rs))
    rsi = rsi.where(avg_loss != 0.0, 100.0)
    rsi = rsi.where(~((avg_gain == 0.0) & (avg_loss == 0.0)), 50.0)
    return rsi


def compute_atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    prev_close = close.shift(1)
    tr = pd.concat(
        [
            high - low,
            (high - prev_close).abs(),
            (low - prev_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    return tr.ewm(alpha=1.0 / period, min_periods=period, adjust=False).mean()


def compute_adx(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.DataFrame:
    up_move = high.diff()
    down_move = -low.diff()
    plus_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0.0)
    minus_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0.0)

    atr = compute_atr(high, low, close, period).replace(0.0, np.nan)
    plus_di = 100.0 * pd.Series(plus_dm, index=close.index).ewm(alpha=1.0 / period, min_periods=period, adjust=False).mean() / atr
    minus_di = 100.0 * pd.Series(minus_dm, index=close.index).ewm(alpha=1.0 / period, min_periods=period, adjust=False).mean() / atr
    dx = 100.0 * (plus_di - minus_di).abs() / (plus_di + minus_di).replace(0.0, np.nan)
    adx = dx.ewm(alpha=1.0 / period, min_periods=period, adjust=False).mean()
    return pd.DataFrame({"adx_14": adx, "plus_di": plus_di, "minus_di": minus_di})


def compute_supertrend(
    high: pd.Series, low: pd.Series, close: pd.Series, period: int = 10, multiplier: float = 3.0
) -> pd.DataFrame:
    atr = compute_atr(high, low, close, period)
    hl2 = (high + low) / 2.0
    upper_basic = hl2 + multiplier * atr
    lower_basic = hl2 - multiplier * atr

    n = len(close)
    final_upper = upper_basic.copy().to_numpy(dtype=float)
    final_lower = lower_basic.copy().to_numpy(dtype=float)
    st = np.full(n, np.nan, dtype=float)
    direction = np.full(n, 0, dtype=int)  # 1 bullish, -1 bearish
    c = close.to_numpy(dtype=float)

    for i in range(n):
        if np.isnan(final_upper[i]) or np.isnan(final_lower[i]):
            continue
        if i == 0 or np.isnan(st[i - 1]):
            st[i] = final_lower[i]
            direction[i] = 1
            continue
        if not (final_upper[i] < final_upper[i - 1] or c[i - 1] > final_upper[i - 1]):
            final_upper[i] = final_upper[i - 1]
        if not (final_lower[i] > final_lower[i - 1] or c[i - 1] < final_lower[i - 1]):
            final_lower[i] = final_lower[i - 1]

        if st[i - 1] == final_upper[i - 1]:
            if c[i] <= final_upper[i]:
                st[i] = final_upper[i]
                direction[i] = -1
            else:
                st[i] = final_lower[i]
                direction[i] = 1
        else:
            if c[i] >= final_lower[i]:
                st[i] = final_lower[i]
                direction[i] = 1
            else:
                st[i] = final_upper[i]
                direction[i] = -1

    return pd.DataFrame({"supertrend": st, "supertrend_direction": direction}, index=close.index)


def compute_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Compute the complete indicator suite on an OHLCV DataFrame.

    Required columns: open, high, low, close. Optional column: volume (may contain NaN/None).
    """
    if df.empty:
        return df.copy()

    out = df.copy()
    close = out["close"].astype(float)
    high = out["high"].astype(float)
    low = out["low"].astype(float)

    # EMAs
    out["ema_9"] = _ema(close, 9)
    out["ema_20"] = _ema(close, 20)
    out["ema_50"] = _ema(close, 50)
    out["ema_200"] = _ema(close, 200)

    # RSI 14
    out["rsi_14"] = compute_rsi(close, 14)

    # MACD (12, 26, 9)
    ema12 = _ema(close, 12)
    ema26 = _ema(close, 26)
    out["macd"] = ema12 - ema26
    out["macd_signal"] = _ema(out["macd"], 9)
    out["macd_hist"] = out["macd"] - out["macd_signal"]

    # ATR & ADX
    out["atr_14"] = compute_atr(high, low, close, 14)
    adx_df = compute_adx(high, low, close, 14)
    out["adx_14"] = adx_df["adx_14"]
    out["plus_di"] = adx_df["plus_di"]
    out["minus_di"] = adx_df["minus_di"]

    # Bollinger Bands (20, 2)
    bb_mid = close.rolling(20, min_periods=20).mean()
    bb_std = close.rolling(20, min_periods=20).std(ddof=0)
    out["bb_middle"] = bb_mid
    out["bb_upper"] = bb_mid + 2.0 * bb_std
    out["bb_lower"] = bb_mid - 2.0 * bb_std

    # Supertrend (10, 3)
    st_df = compute_supertrend(high, low, close, 10, 3.0)
    out["supertrend"] = st_df["supertrend"]
    out["supertrend_direction"] = st_df["supertrend_direction"]

    # Volume-dependent metrics (NEVER interpret missing volume as 0)
    if "volume" in out.columns:
        vol = pd.to_numeric(out["volume"], errors="coerce")
        valid_vol = vol.notna()
        out["volume_sma_20"] = vol.rolling(20, min_periods=5).mean()
        out["relative_volume"] = np.where(
            valid_vol & out["volume_sma_20"].notna() & (out["volume_sma_20"] > 0),
            vol / out["volume_sma_20"],
            np.nan,
        )
        typical_price = (high + low + close) / 3.0
        tpv = typical_price * vol
        cum_tpv = tpv.cumsum()
        cum_vol = vol.cumsum()
        out["vwap"] = np.where(valid_vol & (cum_vol > 0), cum_tpv / cum_vol, np.nan)

        # OBV
        price_dir = np.sign(close.diff()).fillna(0.0)
        obv_delta = np.where(valid_vol, price_dir * vol, np.nan)
        out["obv"] = pd.Series(obv_delta, index=out.index).cumsum()

        # Accumulation / Distribution Line
        hl_range = (high - low).replace(0.0, np.nan)
        mfm = ((close - low) - (high - close)) / hl_range
        mfv = mfm * vol
        out["ad_line"] = mfv.cumsum()
    else:
        for col in ["volume_sma_20", "relative_volume", "vwap", "obv", "ad_line"]:
            out[col] = np.nan

    return out


def compute_pivots_and_cpr(prev_high: float, prev_low: float, prev_close: float) -> Dict[str, float]:
    """Compute Classic Pivot Points and Central Pivot Range (CPR)."""
    pivot = (prev_high + prev_low + prev_close) / 3.0
    bc = (prev_high + prev_low) / 2.0
    tc = (pivot - bc) + pivot
    r1 = 2.0 * pivot - prev_low
    s1 = 2.0 * pivot - prev_high
    r2 = pivot + (prev_high - prev_low)
    s2 = pivot - (prev_high - prev_low)
    r3 = prev_high + 2.0 * (pivot - prev_low)
    s3 = prev_low - 2.0 * (prev_high - pivot)
    return {
        "pivot": round(pivot, 2),
        "cpr_tc": round(max(tc, bc), 2),
        "cpr_bc": round(min(tc, bc), 2),
        "cpr_width_pct": round((abs(tc - bc) / pivot) * 100.0, 3) if pivot else 0.0,
        "r1": round(r1, 2),
        "r2": round(r2, 2),
        "r3": round(r3, 2),
        "s1": round(s1, 2),
        "s2": round(s2, 2),
        "s3": round(s3, 2),
        "prev_day_high": round(prev_high, 2),
        "prev_day_low": round(prev_low, 2),
    }


def compute_opening_range(intraday_df: pd.DataFrame, opening_bars: int = 3) -> Optional[Dict[str, Any]]:
    if intraday_df.empty or len(intraday_df) < opening_bars:
        return None
    orb_slice = intraday_df.iloc[:opening_bars]
    orb_high = float(orb_slice["high"].max())
    orb_low = float(orb_slice["low"].min())
    latest_close = float(intraday_df.iloc[-1]["close"])
    status = "INSIDE_RANGE"
    if latest_close > orb_high:
        status = "BULLISH_BREAKOUT"
    elif latest_close < orb_low:
        status = "BEARISH_BREAKDOWN"
    return {
        "orb_high": round(orb_high, 2),
        "orb_low": round(orb_low, 2),
        "latest_close": round(latest_close, 2),
        "status": status,
    }
