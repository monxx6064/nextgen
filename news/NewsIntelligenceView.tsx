"use client";
import React from "react";
import { DataStatusBadge } from "@/components/DataStatusBadge";
import { useI18n } from "@/hooks/useI18n";

export function NewsIntelligenceView() {
  const { t } = useI18n();
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-xl font-bold">{t("navNews")} & {t("fiiDiiTitle")}</h1>
        <DataStatusBadge status="DATA_UNAVAILABLE" source="no_news_or_fii_feed_configured" />
      </div>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="rounded-xl border border-terminal-border bg-terminal-surface p-5 space-y-2 text-xs text-slate-400">
          <h2 className="text-sm font-semibold text-slate-100">Market News Intelligence (English + Gujarati Summary)</h2>
          <p>Covers RBI, SEBI, NSE/BSE, Earnings, Banking, US Fed, Crude Oil & Geopolitics. Zero fabricated headlines.</p>
        </div>
        <div className="rounded-xl border border-terminal-border bg-terminal-surface p-5 space-y-2 text-xs text-slate-400">
          <h2 className="text-sm font-semibold text-slate-100">{t("fiiDiiTitle")}</h2>
          <p>Tracks FII Cash, DII Cash, FII Index Futures, and FII Index Options with explicit Official Exchange vs. Estimate classification.</p>
        </div>
      </div>
    </div>
  );
}
