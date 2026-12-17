"""Historical Backtesting Engine with Indian NSE Statutory & Brokerage Cost Model.

Key guarantees:
- Zero look-ahead bias: signals computed on bar t close execute at bar t+1 open (+ slippage).
- Full NSE India cost modeling: Brokerage, NSE Exchange Txn Charge, STT, GST (18%), SEBI fee, Stamp Duty.
- Never invents results when historical candle data is missing.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, List
import numpy as np
import pandas as pd

from app.strategies.engine import evaluate_strategy_signals


@dataclass
class IndianCostBreakdown:
    brokerage: float
    exchange_charges: float
    stt: float
    sebi_charges: float
    stamp_duty: float
    gst: float

    @property
    def total(self) -> float:
        return round(
            self.brokerage + self.exchange_charges + self.stt + self.sebi_charges + self.stamp_duty + self.gst,
            2,
        )


def calculate_indian_equity_charges(
    buy_value: float,
    sell_value: float,
    segment: str = "EQUITY_INTRADAY",
) -> IndianCostBreakdown:
    """Calculate realistic NSE India equity transaction costs (INR)."""
    turnover = buy_value + sell_value
    if segment == "EQUITY_DELIVERY":
        brokerage = 0.0  # Zero-brokerage delivery benchmark (configurable)
        stt = 0.001 * turnover  # 0.1% on buy & sell
        stamp_duty = 0.00015 * buy_value  # 0.015% on buy
    else:
        # Intraday equity: min(₹20, 0.03%) per leg
        brokerage = min(20.0, 0.0003 * buy_value) + min(20.0, 0.0003 * sell_value)
        stt = 0.00025 * sell_value  # 0.025% on sell side
        stamp_duty = 0.00003 * buy_value  # 0.003% on buy side

    exchange_charges = 0.0000297 * turnover  # NSE equity txn charge ~0.00297%
    sebi_charges = 0.000001 * turnover  # ₹10 per crore
    gst = 0.18 * (brokerage + exchange_charges + sebi_charges)
    return IndianCostBreakdown(
        brokerage=round(brokerage, 2),
        exchange_charges=round(exchange_charges, 2),
        stt=round(stt, 2),
        sebi_charges=round(sebi_charges, 2),
        stamp_duty=round(stamp_duty, 2),
        gst=round(gst, 2),
    )


def run_backtest(
    df: pd.DataFrame,
    symbol: str,
    strategy_type: str = "EMA_CROSSOVER",
    timeframe: str = "1d",
    initial_capital_inr: float = 500_000.0,
    stop_loss_pct: float = 1.5,
    target_pct: float = 3.0,
    slippage_bps: float = 5.0,
    segment: str = "EQUITY_INTRADAY",
    data_source: str = "HISTORICAL_DATASET",
) -> Dict[str, Any]:
    if df.empty or len(df) < 30:
        return {
            "status": "DATA_UNAVAILABLE",
            "symbol": symbol.upper(),
            "timeframe": timeframe,
            "data_source": data_source,
            "message": "Insufficient historical candles (minimum 30 bars required). Backtest results are never invented.",
            "metrics": None,
            "trades": [],
        }

    work = df.copy().reset_index(drop=True)
    signals = evaluate_strategy_signals(work, strategy_type)
    slip = slippage_bps / 10_000.0

    capital = float(initial_capital_inr)
    equity_curve: List[float] = [capital]
    trades: List[Dict[str, Any]] = []

    in_pos = False
    entry_price = 0.0
    entry_time = ""
    qty = 0
    sl_price = 0.0
    tp_price = 0.0

    # Iterate bar by bar: signal on bar i-1 triggers execution at bar i open (NO look-ahead bias)
    for i in range(1, len(work)):
        row = work.iloc[i]
        prev_sig = int(signals.iloc[i - 1])
        bar_open = float(row["open"])
        bar_high = float(row["high"])
        bar_low = float(row["low"])
        bar_close = float(row["close"])
        bar_ts = str(row["timestamp"]) if "timestamp" in work.columns else str(i)

        if not in_pos and prev_sig == 1:
            exec_entry = bar_open * (1.0 + slip)
            qty = int((capital * 0.95) // exec_entry)
            if qty > 0:
                in_pos = True
                entry_price = exec_entry
                entry_time = bar_ts
                sl_price = entry_price * (1.0 - stop_loss_pct / 100.0)
                tp_price = entry_price * (1.0 + target_pct / 100.0)
        elif in_pos:
            exit_price = None
            exit_reason = ""
            if bar_low <= sl_price:
                exit_price = sl_price * (1.0 - slip)
                exit_reason = "STOP_LOSS"
            elif bar_high >= tp_price:
                exit_price = tp_price * (1.0 - slip)
                exit_reason = "TARGET_HIT"
            elif prev_sig == -1 or i == len(work) - 1:
                exit_price = (bar_open if prev_sig == -1 else bar_close) * (1.0 - slip)
                exit_reason = "SIGNAL_EXIT" if prev_sig == -1 else "END_OF_PERIOD"

            if exit_price is not None:
                buy_val = entry_price * qty
                sell_val = exit_price * qty
                gross_pnl = sell_val - buy_val
                charges = calculate_indian_equity_charges(buy_val, sell_val, segment=segment)
                net_pnl = gross_pnl - charges.total
                capital += net_pnl
                trades.append(
                    {
                        "symbol": symbol.upper(),
                        "side": "LONG",
                        "entry_time": entry_time,
                        "exit_time": bar_ts,
                        "entry_price": round(entry_price, 2),
                        "exit_price": round(exit_price, 2),
                        "quantity": qty,
                        "gross_pnl": round(gross_pnl, 2),
                        "charges_inr": charges.total,
                        "charge_breakdown": {
                            "brokerage": charges.brokerage,
                            "exchange_charges": charges.exchange_charges,
                            "stt": charges.stt,
                            "sebi_charges": charges.sebi_charges,
                            "stamp_duty": charges.stamp_duty,
                            "gst": charges.gst,
                        },
                        "net_pnl": round(net_pnl, 2),
                        "exit_reason": exit_reason,
                    }
                )
                in_pos = False
                qty = 0

        mark_equity = capital + ((bar_close - entry_price) * qty if in_pos else 0.0)
        equity_curve.append(round(mark_equity, 2))

    total_trades = len(trades)
    wins = [t for t in trades if t["net_pnl"] > 0]
    losses = [t for t in trades if t["net_pnl"] <= 0]
    gross_profit = round(sum(t["net_pnl"] for t in wins), 2)
    gross_loss = round(abs(sum(t["net_pnl"] for t in losses)), 2)
    net_pnl = round(sum(t["net_pnl"] for t in trades), 2)
    total_charges = round(sum(t["charges_inr"] for t in trades), 2)
    win_rate = round((len(wins) / total_trades) * 100.0, 2) if total_trades else 0.0
    profit_factor = round(gross_profit / gross_loss, 3) if gross_loss > 0 else (None if gross_profit == 0 else float("inf"))

    avg_win = (gross_profit / len(wins)) if wins else 0.0
    avg_loss = (gross_loss / len(losses)) if losses else 0.0
    avg_rr = round(avg_win / avg_loss, 2) if avg_loss > 0 else None

    eq = np.array(equity_curve, dtype=float)
    peaks = np.maximum.accumulate(eq)
    dd = np.where(peaks > 0, (peaks - eq) / peaks, 0.0)
    max_dd_pct = round(float(dd.max() * 100.0), 2) if len(dd) else 0.0

    # Sharpe ratio from per-bar equity returns (annualized for daily bars when applicable)
    rets = pd.Series(eq).pct_change().dropna()
    sharpe = None
    if len(rets) >= 5 and rets.std() > 0:
        scale = math.sqrt(252) if timeframe == "1d" else math.sqrt(252 * 6)
        sharpe = round(float((rets.mean() / rets.std()) * scale), 3)

    start_period = str(work["timestamp"].iloc[0]) if "timestamp" in work.columns else "bar_0"
    end_period = str(work["timestamp"].iloc[-1]) if "timestamp" in work.columns else f"bar_{len(work)-1}"

    return {
        "status": "COMPLETED",
        "symbol": symbol.upper(),
        "strategy_type": strategy_type,
        "timeframe": timeframe,
        "test_period": {"start": start_period, "end": end_period, "bars": len(work)},
        "data_source": data_source,
        "bias_controls": {
            "look_ahead_bias_prevented": True,
            "execution_assumption": "Bar t close signal executed at bar t+1 open with slippage",
            "survivorship_bias_note": "Single-symbol historical series; use point-in-time index constituents for universe studies.",
        },
        "metrics": {
            "initial_capital_inr": initial_capital_inr,
            "final_capital_inr": round(capital, 2),
            "total_trades": total_trades,
            "winning_trades": len(wins),
            "losing_trades": len(losses),
            "win_rate_pct": win_rate,
            "net_pnl_inr": net_pnl,
            "gross_profit_inr": gross_profit,
            "gross_loss_inr": gross_loss,
            "total_charges_inr": total_charges,
            "max_drawdown_pct": max_dd_pct,
            "profit_factor": None if profit_factor == float("inf") else profit_factor,
            "avg_risk_reward": avg_rr,
            "sharpe_ratio": sharpe,
        },
        "trades": trades,
    }
