"use client";
import React from "react";

const STRATEGIES = [
  "Opening Range Breakout", "EMA Crossover", "VWAP Breakout", "RSI Reversal",
  "Supertrend", "MACD Momentum", "Volume Breakout", "Multi-Indicator Confirmation",
];

export function StrategyLabView() {
  return (
    <div className="space-y-5">
      <h1 className="text-xl font-bold">Strategy Lab (Signals-Only Configuration)</h1>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {STRATEGIES.map((s) => (
          <div key={s} className="rounded-xl border border-terminal-border bg-terminal-surface p-4 space-y-2">
            <div className="text-sm font-semibold text-slate-100">{s}</div>
            <p className="text-xs text-slate-400">Configure symbols, timeframe (1m–1d), SL/Target %, and R:R via POST /api/v1/strategies.</p>
          </div>
        ))}
      </div>
    </div>
  );
}
