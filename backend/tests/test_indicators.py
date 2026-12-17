import unittest
import numpy as np
import pandas as pd

from app.indicators.engine import (
    compute_all_indicators,
    compute_opening_range,
    compute_pivots_and_cpr,
    compute_rsi,
)


def make_synthetic_ohlcv(n: int = 80, trend: float = 1.5, include_volume: bool = True) -> pd.DataFrame:
    """Deterministic test fixture (unit tests only, never used as live market data)."""
    prices = [1000.0 + i * trend + (5.0 if i % 2 == 0 else -2.0) for i in range(n)]
    rows = []
    for i, c in enumerate(prices):
        o = c - 3.0 if trend >= 0 else c + 3.0
        h = max(o, c) + 6.0
        l = min(o, c) - 6.0
        vol = (100_000 + i * 2500) if include_volume else None
        rows.append({
            "timestamp": f"2026-01-{(i % 28) + 1:02d}T09:{15 + (i % 40):02d}:00+05:30",
            "open": o,
            "high": h,
            "low": l,
            "close": c,
            "volume": vol,
        })
    return pd.DataFrame(rows)


class TestTechnicalIndicators(unittest.TestCase):
    def test_all_indicators_computed_accurately(self) -> None:
        df = make_synthetic_ohlcv(80, trend=2.0, include_volume=True)
        out = compute_all_indicators(df)
        for col in [
            "ema_9", "ema_20", "ema_50", "ema_200", "rsi_14", "macd",
            "macd_signal", "macd_hist", "atr_14", "adx_14", "bb_upper",
            "bb_middle", "bb_lower", "supertrend", "supertrend_direction",
            "volume_sma_20", "relative_volume", "vwap", "obv", "ad_line",
        ]:
            self.assertIn(col, out.columns)
        # Strong uptrend should have EMA9 > EMA20 > EMA50 and RSI > 60
        last = out.iloc[-1]
        self.assertGreater(last["ema_9"], last["ema_20"])
        self.assertGreater(last["ema_20"], last["ema_50"])
        self.assertGreater(last["rsi_14"], 60.0)
        self.assertEqual(int(last["supertrend_direction"]), 1)

    def test_missing_volume_never_interpreted_as_zero(self) -> None:
        df = make_synthetic_ohlcv(40, trend=1.0, include_volume=False)
        out = compute_all_indicators(df)
        self.assertTrue(out["relative_volume"].isna().all())
        self.assertTrue(out["vwap"].isna().all())
        self.assertTrue(out["volume_sma_20"].isna().all())

    def test_rsi_bounds(self) -> None:
        flat = pd.Series([100.0] * 30)
        rsi_flat = compute_rsi(flat, 14)
        self.assertAlmostEqual(float(rsi_flat.iloc[-1]), 50.0, places=2)

    def test_pivots_and_cpr(self) -> None:
        piv = compute_pivots_and_cpr(prev_high=24500.0, prev_low=24200.0, prev_close=24400.0)
        self.assertAlmostEqual(piv["pivot"], 24366.67, places=2)
        self.assertGreaterEqual(piv["cpr_tc"], piv["cpr_bc"])
        self.assertGreater(piv["r1"], piv["pivot"])
        self.assertLess(piv["s1"], piv["pivot"])

    def test_opening_range_breakout(self) -> None:
        df = make_synthetic_ohlcv(20, trend=5.0)
        orb = compute_opening_range(df, opening_bars=3)
        self.assertIsNotNone(orb)
        self.assertEqual(orb["status"], "BULLISH_BREAKOUT")


if __name__ == "__main__":
    unittest.main()
