"""Rule-Based AI-Assisted Signal Generation Engine & Volume Intelligence Module.

IMPORTANT STATISTICAL INTEGRITY POLICY:
- Uses deterministic weighted technical rules initially.
- Confidence score is explicitly labeled `RULE_BASED_SCORE` (0-100), NEVER
  presented as a statistically validated win probability unless calibrated
  via out-of-sample testing on sufficient verified historical data.
- Missing volume is NEVER interpreted as zero.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd

from app.indicators.engine import compute_all_indicators
from app.schemas.schemas import DataStatus, SignalDirection, SignalItem, Timeframe

IST = timezone(timedelta(hours=5, minutes=30))

DEFAULT_WEIGHTS: Dict[str, float] = {
    "ema_trend": 20.0,
    "supertrend": 18.0,
    "macd": 14.0,
    "rsi": 12.0,
    "vwap": 12.0,
    "adx_strength": 10.0,
    "bollinger": 6.0,
    "volume_confirmation": 8.0,
}

TIMEFRAME_VALIDITY_MINUTES: Dict[str, int] = {
    "1m": 10,
    "3m": 20,
    "5m": 30,
    "15m": 90,
    "30m": 180,
    "1h": 360,
    "1d": 1440,
}


def analyze_volume(df: pd.DataFrame) -> Dict[str, Any]:
    """Advanced Volume Intelligence module. Never interprets missing volume as zero."""
    if df.empty or "volume" not in df.columns:
        return {
            "volume_available": False,
            "current_volume": None,
            "volume_sma_20": None,
            "relative_volume": None,
            "vwap": None,
            "obv_trend": "UNAVAILABLE",
            "ad_trend": "UNAVAILABLE",
            "volume_confirmation": "UNAVAILABLE",
            "alerts": [],
            "message": "Volume data unavailable for this feed/symbol.",
        }

    enriched = compute_all_indicators(df) if "relative_volume" not in df.columns else df
    latest = enriched.iloc[-1]
    vol_raw = latest.get("volume")
    if vol_raw is None or pd.isna(vol_raw):
        return {
            "volume_available": False,
            "current_volume": None,
            "volume_sma_20": None,
            "relative_volume": None,
            "vwap": float(latest["vwap"]) if pd.notna(latest.get("vwap")) else None,
            "obv_trend": "UNAVAILABLE",
            "ad_trend": "UNAVAILABLE",
            "volume_confirmation": "UNAVAILABLE",
            "alerts": [],
            "message": "Latest bar volume is missing; missing volume is not treated as zero.",
        }

    cur_vol = int(vol_raw)
    vol_sma = float(latest["volume_sma_20"]) if pd.notna(latest.get("volume_sma_20")) else None
    rvol = float(latest["relative_volume"]) if pd.notna(latest.get("relative_volume")) else None
    vwap = float(latest["vwap"]) if pd.notna(latest.get("vwap")) else None

    alerts: List[str] = []
    price_change = float(latest["close"] - latest["open"])
    if rvol is not None and rvol >= 2.0:
        alerts.append("Unusual volume detected")
        if price_change > 0:
            alerts.append("Bullish volume breakout")
        elif price_change < 0:
            alerts.append("Bearish volume breakout")

    obv_series = enriched["obv"].dropna()
    obv_trend = "FLAT"
    if len(obv_series) >= 5:
        if obv_series.iloc[-1] > obv_series.iloc[-5]:
            obv_trend = "RISING"
        elif obv_series.iloc[-1] < obv_series.iloc[-5]:
            obv_trend = "FALLING"

    ad_series = enriched["ad_line"].dropna()
    ad_trend = "FLAT"
    if len(ad_series) >= 5:
        if ad_series.iloc[-1] > ad_series.iloc[-5]:
            ad_trend = "ACCUMULATION"
        elif ad_series.iloc[-1] < ad_series.iloc[-5]:
            ad_trend = "DISTRIBUTION"

    # Price-volume divergence check over last 5 bars
    if len(enriched) >= 6:
        price_5 = float(enriched["close"].iloc[-1] - enriched["close"].iloc[-5])
        if (price_5 > 0 and obv_trend == "FALLING") or (price_5 < 0 and obv_trend == "RISING"):
            alerts.append("Price-volume divergence")

    confirmation = "NEUTRAL"
    if rvol is not None and rvol >= 1.3:
        confirmation = "CONFIRMED_BULLISH" if price_change > 0 else "CONFIRMED_BEARISH"

    return {
        "volume_available": True,
        "current_volume": cur_vol,
        "volume_sma_20": round(vol_sma, 2) if vol_sma is not None else None,
        "relative_volume": round(rvol, 2) if rvol is not None else None,
        "vwap": round(vwap, 2) if vwap is not None else None,
        "price_vs_vwap": "ABOVE_VWAP" if (vwap is not None and latest["close"] >= vwap) else ("BELOW_VWAP" if vwap is not None else "UNAVAILABLE"),
        "obv_trend": obv_trend,
        "ad_trend": ad_trend,
        "volume_confirmation": confirmation,
        "alerts": alerts,
    }


def generate_signal(
    symbol: str,
    df: pd.DataFrame,
    timeframe: Timeframe = "15m",
    source: str = "HISTORICAL_DATA",
    data_status: DataStatus = DataStatus.HISTORICAL_DATA,
    weights: Optional[Dict[str, float]] = None,
) -> Optional[SignalItem]:
    """Generate a deterministic, fully explained trading signal from OHLCV candles."""
    if df.empty or len(df) < 30:
        return None

    w = {**DEFAULT_WEIGHTS, **(weights or {})}
    enriched = compute_all_indicators(df)
    last = enriched.iloc[-1]
    vol_info = analyze_volume(enriched)

    price = float(last["close"])
    atr = float(last["atr_14"]) if pd.notna(last["atr_14"]) and last["atr_14"] > 0 else price * 0.01

    score = 0.0  # -100 to +100
    max_weight = 0.0
    reasons: List[str] = []

    # 1. EMA trend alignment
    max_weight += w["ema_trend"]
    if last["ema_9"] > last["ema_20"] > last["ema_50"]:
        score += w["ema_trend"]
        reasons.append("Bullish EMA stack (EMA9 > EMA20 > EMA50)")
    elif last["ema_9"] < last["ema_20"] < last["ema_50"]:
        score -= w["ema_trend"]
        reasons.append("Bearish EMA stack (EMA9 < EMA20 < EMA50)")
    elif last["ema_9"] > last["ema_20"]:
        score += w["ema_trend"] * 0.4
        reasons.append("Short-term EMA9 above EMA20")
    else:
        score -= w["ema_trend"] * 0.4
        reasons.append("Short-term EMA9 below EMA20")

    # 2. Supertrend
    max_weight += w["supertrend"]
    st_dir = int(last["supertrend_direction"]) if pd.notna(last["supertrend_direction"]) else 0
    if st_dir == 1:
        score += w["supertrend"]
        reasons.append(f"Supertrend bullish above {last['supertrend']:.2f}")
    elif st_dir == -1:
        score -= w["supertrend"]
        reasons.append(f"Supertrend bearish below {last['supertrend']:.2f}")

    # 3. MACD momentum
    max_weight += w["macd"]
    if last["macd"] > last["macd_signal"] and last["macd_hist"] > 0:
        score += w["macd"]
        reasons.append("MACD bullish above signal line")
    elif last["macd"] < last["macd_signal"] and last["macd_hist"] < 0:
        score -= w["macd"]
        reasons.append("MACD bearish below signal line")

    # 4. RSI 14
    max_weight += w["rsi"]
    rsi = float(last["rsi_14"]) if pd.notna(last["rsi_14"]) else 50.0
    if 55 <= rsi <= 72:
        score += w["rsi"]
        reasons.append(f"RSI(14) at {rsi:.1f} indicates healthy bullish momentum")
    elif 28 <= rsi <= 45:
        score -= w["rsi"]
        reasons.append(f"RSI(14) at {rsi:.1f} indicates bearish momentum")
    elif rsi > 75:
        score -= w["rsi"] * 0.5
        reasons.append(f"RSI(14) overbought at {rsi:.1f}")
    elif rsi < 25:
        score += w["rsi"] * 0.5
        reasons.append(f"RSI(14) oversold at {rsi:.1f}")

    # 5. VWAP (only when available)
    if pd.notna(last.get("vwap")):
        max_weight += w["vwap"]
        vwap = float(last["vwap"])
        if price > vwap:
            score += w["vwap"]
            reasons.append(f"Price trading above VWAP ({vwap:.2f})")
        else:
            score -= w["vwap"]
            reasons.append(f"Price trading below VWAP ({vwap:.2f})")

    # 6. ADX trend strength amplifier
    adx = float(last["adx_14"]) if pd.notna(last["adx_14"]) else 0.0
    if adx >= 25.0:
        max_weight += w["adx_strength"]
        if last["plus_di"] > last["minus_di"]:
            score += w["adx_strength"]
            reasons.append(f"Strong trend confirmed by ADX ({adx:.1f}, +DI > -DI)")
        else:
            score -= w["adx_strength"]
            reasons.append(f"Strong downtrend confirmed by ADX ({adx:.1f}, -DI > +DI)")

    # 7. Bollinger Bands
    if pd.notna(last.get("bb_middle")):
        max_weight += w["bollinger"]
        if price > float(last["bb_middle"]):
            score += w["bollinger"] * 0.6
        else:
            score -= w["bollinger"] * 0.6

    # 8. Volume confirmation (only if volume is present)
    if vol_info["volume_available"] and vol_info["relative_volume"] is not None:
        max_weight += w["volume_confirmation"]
        if vol_info["volume_confirmation"] == "CONFIRMED_BULLISH":
            score += w["volume_confirmation"]
            reasons.append(f"Bullish volume confirmation (RVOL {vol_info['relative_volume']:.2f}x)")
        elif vol_info["volume_confirmation"] == "CONFIRMED_BEARISH":
            score -= w["volume_confirmation"]
            reasons.append(f"Bearish volume confirmation (RVOL {vol_info['relative_volume']:.2f}x)")

    normalized = (score / max_weight) * 100.0 if max_weight > 0 else 0.0
    confidence = round(min(100.0, abs(normalized)), 1)

    if normalized >= 55:
        direction = SignalDirection.STRONG_BUY
    elif normalized >= 22:
        direction = SignalDirection.BUY
    elif normalized <= -55:
        direction = SignalDirection.STRONG_SELL
    elif normalized <= -22:
        direction = SignalDirection.SELL
    else:
        direction = SignalDirection.HOLD

    # ATR-based Entry Zone, Stop Loss, and Targets
    entry_band = round(atr * 0.25, 2)
    entry_zone = [round(price - entry_band, 2), round(price + entry_band, 2)]

    if direction in (SignalDirection.STRONG_BUY, SignalDirection.BUY):
        stop_loss = round(price - 1.5 * atr, 2)
        risk = max(price - stop_loss, 0.05)
        t1 = round(price + 1.5 * risk, 2)
        t2 = round(price + 2.5 * risk, 2)
        t3 = round(price + 3.5 * risk, 2)
        invalidation = f"Candle close below ₹{stop_loss:.2f} (1.5x ATR invalidation level) or Supertrend flip bearish."
    elif direction in (SignalDirection.STRONG_SELL, SignalDirection.SELL):
        stop_loss = round(price + 1.5 * atr, 2)
        risk = max(stop_loss - price, 0.05)
        t1 = round(price - 1.5 * risk, 2)
        t2 = round(price - 2.5 * risk, 2)
        t3 = round(price - 3.5 * risk, 2)
        invalidation = f"Candle close above ₹{stop_loss:.2f} (1.5x ATR invalidation level) or Supertrend flip bullish."
    else:
        stop_loss = round(price - 1.5 * atr, 2)
        risk = max(price - stop_loss, 0.05)
        t1 = round(price + 1.0 * risk, 2)
        t2 = round(price + 1.8 * risk, 2)
        t3 = round(price + 2.5 * risk, 2)
        invalidation = f"Breakout outside ₹{price - atr:.2f} – ₹{price + atr:.2f} range with volume confirmation."

    rr = round(abs(t2 - price) / risk, 2) if risk > 0 else 0.0
    now = datetime.now(IST)
    expires = now + timedelta(minutes=TIMEFRAME_VALIDITY_MINUTES.get(timeframe, 60))

    return SignalItem(
        id=str(uuid.uuid4()),
        symbol=symbol.upper(),
        direction=direction,
        current_price=round(price, 2),
        entry_zone=entry_zone,
        stop_loss=stop_loss,
        target_1=t1,
        target_2=t2,
        target_3=t3,
        risk_to_reward_ratio=rr,
        confidence_score=confidence,
        confidence_label="RULE_BASED_SCORE",
        timeframe=timeframe,
        generated_at=now.isoformat(),
        expires_at=expires.isoformat(),
        technical_explanation="; ".join(reasons) if reasons else "Indicators mixed; no directional edge.",
        invalidation_condition=invalidation,
        indicators={
            "ema_9": round(float(last["ema_9"]), 2),
            "ema_20": round(float(last["ema_20"]), 2),
            "ema_50": round(float(last["ema_50"]), 2),
            "ema_200": round(float(last["ema_200"]), 2),
            "rsi_14": round(rsi, 2),
            "macd": round(float(last["macd"]), 4),
            "macd_signal": round(float(last["macd_signal"]), 4),
            "atr_14": round(atr, 2),
            "adx_14": round(adx, 2),
            "supertrend": round(float(last["supertrend"]), 2) if pd.notna(last["supertrend"]) else None,
            "supertrend_direction": st_dir,
            "vwap": vol_info["vwap"],
            "relative_volume": vol_info["relative_volume"],
        },
        source=source,
        data_status=data_status,
    )


def synthesize_multi_timeframe(signals_by_tf: Dict[str, SignalItem]) -> Dict[str, Any]:
    """Aggregate multiple timeframe signals into a higher-timeframe consensus view."""
    score_map = {
        SignalDirection.STRONG_BUY: 2,
        SignalDirection.BUY: 1,
        SignalDirection.HOLD: 0,
        SignalDirection.SELL: -1,
        SignalDirection.STRONG_SELL: -2,
    }
    if not signals_by_tf:
        return {"consensus": "DATA_UNAVAILABLE", "alignment_score": 0.0, "timeframes": {}}
    total = sum(score_map[s.direction] for s in signals_by_tf.values())
    max_possible = 2 * len(signals_by_tf)
    ratio = total / max_possible
    if ratio >= 0.6:
        consensus = "STRONG BUY"
    elif ratio >= 0.2:
        consensus = "BUY"
    elif ratio <= -0.6:
        consensus = "STRONG SELL"
    elif ratio <= -0.2:
        consensus = "SELL"
    else:
        consensus = "HOLD"
    return {
        "consensus": consensus,
        "alignment_score": round(abs(ratio) * 100.0, 1),
        "confidence_label": "RULE_BASED_SCORE",
        "timeframes": {tf: sig.direction.value for tf, sig in signals_by_tf.items()},
    }
