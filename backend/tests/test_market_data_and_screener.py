import unittest
from app.market_data.engine import TickProcessor, aggregate_candles
from app.schemas.schemas import OHLCVCandle
from app.screener.engine import evaluate_stock_for_screener, filter_and_sort_screener
from tests.test_indicators import make_synthetic_ohlcv


class TestMarketDataAndScreener(unittest.TestCase):
    def test_duplicate_tick_prevention_and_validation(self) -> None:
        tp = TickProcessor()
        tick = {"symbol": "RELIANCE", "ltp": 2950.5, "volume": 12000, "timestamp": "2026-12-17T10:00:01+05:30"}
        ok1, _ = tp.validate_and_deduplicate(tick)
        ok2, reason2 = tp.validate_and_deduplicate(tick)
        self.assertTrue(ok1)
        self.assertFalse(ok2)
        self.assertEqual(reason2, "Duplicate tick")

        bad_ok, _ = tp.validate_and_deduplicate({"symbol": "TCS", "ltp": -10.0, "timestamp": "2026-12-17T10:00:01+05:30"})
        self.assertFalse(bad_ok)

    def test_candle_aggregation_preserves_none_volume(self) -> None:
        candles = [
            OHLCVCandle(timestamp=f"2026-12-17T09:{15 + i:02d}:00+05:30", open=100 + i, high=102 + i, low=99 + i, close=101 + i, volume=None)
            for i in range(10)
        ]
        agg5 = aggregate_candles(candles, "5m")
        self.assertEqual(len(agg5), 2)
        self.assertIsNone(agg5[0].volume)
        self.assertEqual(agg5[0].open, 100.0)
        self.assertEqual(agg5[0].close, 105.0)

    def test_screener_evaluation_and_filtering(self) -> None:
        df = make_synthetic_ohlcv(50, trend=3.0, include_volume=True)
        row = evaluate_stock_for_screener("INFY", df, sector="IT")
        self.assertIsNotNone(row)
        self.assertTrue(row["flags"]["supertrend_bullish"])
        filtered = filter_and_sort_screener([row], filter_name="supertrend_bullish")
        self.assertEqual(len(filtered), 1)


if __name__ == "__main__":
    unittest.main()
