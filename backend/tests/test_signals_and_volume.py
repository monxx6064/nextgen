import unittest
import pandas as pd

from app.schemas.schemas import DataStatus, SignalDirection
from app.signals.engine import analyze_volume, generate_signal, synthesize_multi_timeframe
from tests.test_indicators import make_synthetic_ohlcv


class TestSignalsAndVolume(unittest.TestCase):
    def test_bullish_signal_contains_all_15_required_fields(self) -> None:
        df = make_synthetic_ohlcv(80, trend=3.0, include_volume=True)
        # Add volume spike on latest bar
        df.loc[df.index[-1], "volume"] = 800_000
        sig = generate_signal("NIFTY 50", df, timeframe="15m", source="unit_test_fixture", data_status=DataStatus.HISTORICAL_DATA)
        self.assertIsNotNone(sig)
        self.assertIn(sig.direction, (SignalDirection.STRONG_BUY, SignalDirection.BUY))
        self.assertEqual(sig.confidence_label, "RULE_BASED_SCORE")
        self.assertEqual(len(sig.entry_zone), 2)
        self.assertLess(sig.stop_loss, sig.current_price)
        self.assertGreater(sig.target_1, sig.current_price)
        self.assertGreater(sig.target_2, sig.target_1)
        self.assertGreater(sig.target_3, sig.target_2)
        self.assertGreater(sig.risk_to_reward_ratio, 0)
        self.assertTrue(len(sig.technical_explanation) > 10)
        self.assertTrue(len(sig.invalidation_condition) > 10)

    def test_volume_spike_alert_and_missing_volume_safety(self) -> None:
        df = make_synthetic_ohlcv(40, trend=2.0, include_volume=True)
        df.loc[df.index[-1], "volume"] = 1_500_000
        vol = analyze_volume(df)
        self.assertTrue(vol["volume_available"])
        self.assertIn("Unusual volume detected", vol["alerts"])
        self.assertIn("Bullish volume breakout", vol["alerts"])

        df_no_vol = make_synthetic_ohlcv(40, trend=2.0, include_volume=False)
        vol_missing = analyze_volume(df_no_vol)
        self.assertFalse(vol_missing["volume_available"])
        self.assertIsNone(vol_missing["current_volume"])

    def test_multi_timeframe_synthesis(self) -> None:
        df = make_synthetic_ohlcv(80, trend=3.0, include_volume=True)
        s5 = generate_signal("RELIANCE", df, timeframe="5m")
        s15 = generate_signal("RELIANCE", df, timeframe="15m")
        summary = synthesize_multi_timeframe({"5m": s5, "15m": s15})
        self.assertIn(summary["consensus"], ("STRONG BUY", "BUY"))
        self.assertEqual(summary["confidence_label"], "RULE_BASED_SCORE")


if __name__ == "__main__":
    unittest.main()
