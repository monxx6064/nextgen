"use client";
import React from "react";
import { DataStatusBadge } from "@/components/DataStatusBadge";
import { useI18n } from "@/hooks/useI18n";

export function SignalsView() {
  const { t } = useI18n();
  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold">{t("navSignals")}</h1>
          <p className="text-xs text-slate-400 mt-1">{t("confidenceNote")}</p>
        </div>
        <DataStatusBadge status="DATA_UNAVAILABLE" source="signal_engine_idle" />
      </div>
      <div className="rounded-xl border border-terminal-border bg-terminal-surface p-6 space-y-2 text-xs text-slate-300">
        <p className="font-semibold text-amber-300">Rule-Based Multi-Timeframe Signal Engine Ready</p>
        <p className="text-slate-400">
          Every generated signal includes: Symbol, Direction (STRONG BUY / BUY / HOLD / SELL / STRONG SELL), Current Price, Entry Zone, Stop Loss, Targets 1-3, Risk-to-Reward, Rule-Based Confidence Score, Timeframe, Generation & Expiry Time, Technical Explanation, and Invalidation Condition.
        </p>
      </div>
    </div>
  );
}
