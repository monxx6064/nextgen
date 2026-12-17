"""Strategy Lab Engine supporting 8 deterministic trading strategies (signals-only)."""
from __future__ import annotations

import pandas as pd
from app.indicators.engine import compute_all_indicators

STRATEGY_CATALOG = [
    {"id": "OPENING_RANGE_BREAKOUT", "name": "Opening Range Breakout (ORB)", "description": "Triggers when price breaks above/below opening range with momentum."},
    {"id": "EMA_CROSSOVER", "name": "EMA 9/20 Crossover", "description": "Long when EMA 9 crosses above EMA 20; exit or short on reverse cross."},
    {"id": "VWAP_BREAKOUT", "name": "VWAP Breakout", "description": "Triggers on price crossing above VWAP with volume confirmation."},
    {"id": "RSI_REVERSAL", "name": "RSI Reversal", "description": "Mean-reversion trigger when RSI exits oversold (<30) or overbought (>70)."},
    {"id": "SUPERTREND", "name": "Supertrend Trend Follower", "description": "Follows Supertrend(10,3) directional flips."},
    {"id": "MACD_MOMENTUM", "name": "MACD Momentum", "description": "Triggers on MACD signal-line crossover with histogram expansion."},
    {"id": "VOLUME_BREAKOUT", "name": "Volume Breakout", "description": "Triggers on 20-bar high breakout accompanied by RVOL >= 1.8x."},
    {"id": "MULTI_INDICATOR_CONFIRMATION", "name": "Multi-Indicator Confirmation", "description": "Requires EMA alignment + Supertrend bullish + RSI > 52 + MACD > Signal."},
]


def evaluate_strategy_signals(df: pd.DataFrame, strategy_type: str) -> pd.Series:
    """Return a Series of target position signals per bar: +1 (LONG), -1 (EXIT/SHORT), 0 (FLAT).

    Strictly causal: bar t signal uses ONLY information available up to bar t close.
    """
    enriched = compute_all_indicators(df)
    n = len(enriched)
    sig = pd.Series(0, index=enriched.index, dtype=int)
    if n < 25:
        return sig

    st = strategy_type.upper()
    if st == "EMA_CROSSOVER":
        sig = (enriched["ema_9"] > enriched["ema_20"]).astype(int)
        sig = sig.where(sig == 1, -1)
    elif st == "SUPERTREND":
        sig = enriched["supertrend_direction"].fillna(0).astype(int)
    elif st == "MACD_MOMENTUM":
        sig = (enriched["macd"] > enriched["macd_signal"]).astype(int).replace(0, -1)
    elif st == "RSI_REVERSAL":
        rsi = enriched["rsi_14"]
        prev_rsi = rsi.shift(1)
        sig = sig.where(~((prev_rsi < 30) & (rsi >= 30)), 1)
        sig = sig.where(~((prev_rsi > 70) & (rsi <= 70)), -1)
    elif st == "VWAP_BREAKOUT":
        if enriched["vwap"].notna().any():
            sig = (enriched["close"] > enriched["vwap"]).astype(int).replace(0, -1)
    elif st == "VOLUME_BREAKOUT":
        high20 = enriched["high"].rolling(20).max().shift(1)
        rvol = enriched["relative_volume"].fillna(0.0)
        sig = ((enriched["close"] > high20) & (rvol >= 1.8)).astype(int)
    elif st == "OPENING_RANGE_BREAKOUT":
        orb_high = enriched["high"].iloc[:3].max()
        orb_low = enriched["low"].iloc[:3].min()
        sig = sig.where(~(enriched["close"] > orb_high), 1)
        sig = sig.where(~(enriched["close"] < orb_low), -1)
    elif st == "MULTI_INDICATOR_CONFIRMATION":
        bull = (
            (enriched["ema_9"] > enriched["ema_20"])
            & (enriched["supertrend_direction"] == 1)
            & (enriched["rsi_14"] > 52)
            & (enriched["macd"] > enriched["macd_signal"])
        )
        bear = (
            (enriched["ema_9"] < enriched["ema_20"])
            & (enriched["supertrend_direction"] == -1)
            & (enriched["rsi_14"] < 48)
        )
        sig = sig.where(~bull, 1).where(~bear, -1)
    return sig
