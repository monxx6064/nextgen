"use client";
import React from "react";

export function BacktestingView() {
  return (
    <div className="space-y-5">
      <h1 className="text-xl font-bold">Historical Backtesting Engine (NSE Cost Model)</h1>
      <div className="rounded-xl border border-terminal-border bg-terminal-surface p-5 space-y-3 text-xs text-slate-300">
        <p>Includes Brokerage, NSE Exchange Charges, STT, GST (18%), SEBI Turnover Fee, Stamp Duty, and Slippage.</p>
        <p className="text-slate-400">
          Look-ahead bias is prevented by executing bar-t close signals on bar-(t+1) open. Submit verified historical candles to <code>POST /api/v1/backtest/run</code> to generate real metrics — results are never fabricated.
        </p>
      </div>
    </div>
  );
}
