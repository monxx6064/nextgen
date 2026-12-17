import unittest
import pandas as pd

from app.backtesting.engine import calculate_indian_equity_charges, run_backtest
from tests.test_indicators import make_synthetic_ohlcv


class TestBacktestingEngine(unittest.TestCase):
    def test_indian_nse_cost_model(self) -> None:
        costs = calculate_indian_equity_charges(buy_value=200_000.0, sell_value=204_000.0, segment="EQUITY_INTRADAY")
        self.assertEqual(costs.brokerage, 40.0)  # ₹20 buy + ₹20 sell cap
        self.assertAlmostEqual(costs.stt, 51.0, places=2)  # 0.025% of sell_value
        self.assertGreater(costs.gst, 0)
        self.assertGreater(costs.exchange_charges, 0)
        self.assertGreater(costs.stamp_duty, 0)
        self.assertGreater(costs.total, 95.0)

    def test_backtest_refuses_empty_data(self) -> None:
        res = run_backtest(pd.DataFrame(), symbol="TCS", strategy_type="EMA_CROSSOVER")
        self.assertEqual(res["status"], "DATA_UNAVAILABLE")
        self.assertIsNone(res["metrics"])

    def test_backtest_runs_with_no_lookahead_and_computes_metrics(self) -> None:
        df = make_synthetic_ohlcv(90, trend=2.5, include_volume=True)
        res = run_backtest(
            df=df,
            symbol="RELIANCE",
            strategy_type="EMA_CROSSOVER",
            timeframe="1d",
            initial_capital_inr=500_000.0,
            stop_loss_pct=2.0,
            target_pct=4.0,
        )
        self.assertEqual(res["status"], "COMPLETED")
        self.assertTrue(res["bias_controls"]["look_ahead_bias_prevented"])
        m = res["metrics"]
        self.assertGreaterEqual(m["total_trades"], 1)
        self.assertGreater(m["total_charges_inr"], 0)
        self.assertEqual(m["winning_trades"] + m["losing_trades"], m["total_trades"])


if __name__ == "__main__":
    unittest.main()
