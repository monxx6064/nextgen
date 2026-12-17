"use client";
import React, { useState } from "react";
import { DataStatusBadge } from "@/components/DataStatusBadge";

const FILTERS = [
  "top_gainers", "top_losers", "volume_breakout", "rsi_breakout", "ema_crossover",
  "macd_crossover", "vwap_breakout", "supertrend_bullish", "supertrend_bearish",
  "high_relative_volume", "near_52w_high", "near_52w_low", "breakout_candidates", "breakdown_candidates",
];

export function ScreenerView() {
  const [selected, setSelected] = useState<string>("volume_breakout");
  const [query, setQuery] = useState("");

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-xl font-bold">AI Stock Screener (NSE)</h1>
        <DataStatusBadge status="DATA_UNAVAILABLE" source="no_provider_configured" />
      </div>
      <input
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder="Search NSE symbol (e.g., RELIANCE, TCS, HDFCBANK)..."
        className="w-full md:w-96 px-3 py-2 rounded-lg bg-terminal-surface border border-terminal-border text-sm"
      />
      <div className="flex flex-wrap gap-2">
        {FILTERS.map((f) => (
          <button
            key={f}
            onClick={() => setSelected(f)}
            className={`px-3 py-1.5 rounded-full text-xs font-mono border ${
              selected === f ? "bg-blue-600/20 border-blue-500 text-blue-300" : "bg-terminal-surface border-terminal-border text-slate-400"
            }`}
          >
            {f.replace(/_/g, " ")}
          </button>
        ))}
      </div>
      <div className="rounded-xl border border-terminal-border bg-terminal-surface p-6 text-xs text-slate-400 font-mono">
        Filter active: <span className="text-slate-200">{selected}</span>. Connect a licensed NSE feed or load historical CSVs in backend to screen live symbols.
      </div>
    </div>
  );
}
