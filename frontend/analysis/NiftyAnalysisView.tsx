"use client";
import React from "react";
import { DataStatusBadge } from "@/components/DataStatusBadge";

export function NiftyAnalysisView() {
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-xl font-bold">NIFTY 50, BANK NIFTY & Options Chain Intelligence</h1>
        <DataStatusBadge status="DATA_UNAVAILABLE" source="licensed_options_provider_required" />
      </div>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="rounded-xl border border-terminal-border bg-terminal-surface p-5 space-y-2">
          <h2 className="text-sm font-semibold text-blue-300">Technical Structure (CPR, Pivots, ORB, VWAP, ATR)</h2>
          <p className="text-xs text-slate-400">
            Computes Classic Pivot Points, Central Pivot Range (TC/BC), Previous Day High/Low, Opening Range Breakout, and ATR-based support/resistance once verified NSE index candles are connected.
          </p>
        </div>
        <div className="rounded-xl border border-terminal-border bg-terminal-surface p-5 space-y-2">
          <h2 className="text-sm font-semibold text-amber-300">Options Chain (CE/PE OI, PCR, Max Pain, IV, Greeks)</h2>
          <p className="text-xs text-slate-400">
            DATA UNAVAILABLE: Option-chain values, OI changes, PCR, and Max Pain are strictly sourced from a licensed NSE F&O data feed and are never fabricated.
          </p>
        </div>
      </div>
    </div>
  );
}
