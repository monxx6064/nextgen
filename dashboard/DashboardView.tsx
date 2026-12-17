"use client";
import React, { useEffect, useState } from "react";
import { DataStatusBadge } from "@/components/DataStatusBadge";
import { CandlestickChart } from "@/components/CandlestickChart";
import { useI18n } from "@/hooks/useI18n";
import { marketApi } from "@/services/api";

const INDIAN_INDICES = ["NIFTY 50", "NIFTY BANK", "NIFTY FIN SERVICE", "NIFTY MIDCAP 100", "INDIA VIX"];
const GLOBAL_MARKETS = ["GIFT NIFTY", "DOW JONES", "NASDAQ", "S&P 500", "US DOLLAR INDEX", "CRUDE OIL", "GOLD", "BITCOIN"];

export function DashboardView() {
  const { t } = useI18n();
  const [overview, setOverview] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    marketApi
      .overview()
      .then(setOverview)
      .catch((e) => setError(e.message));
  }, []);

  const indices = overview?.indian_indices || INDIAN_INDICES.map((s) => ({ symbol: s, ltp: null, percentage_change: null, data_status: "DATA_UNAVAILABLE" }));
  const globals = overview?.global_markets || GLOBAL_MARKETS.map((s) => ({ symbol: s, ltp: null, percentage_change: null, data_status: "DATA_UNAVAILABLE" }));

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold tracking-tight">{t("navDashboard")}</h1>
          <p className="text-xs text-slate-400 mt-0.5">{t("noProviderMsg")}</p>
        </div>
        <DataStatusBadge
          status={overview?.provider?.data_freshness || "DATA_UNAVAILABLE"}
          source={overview?.provider?.provider_name || "unconfigured"}
          timestamp={overview?.timestamp || null}
        />
      </div>

      {error && (
        <div className="rounded-lg border border-amber-500/40 bg-amber-500/10 px-4 py-3 text-xs text-amber-300">
          Authenticate via <code>/settings</code> or API token to load live backend status ({error}).
        </div>
      )}

      {/* A. Indian Market Overview */}
      <section className="space-y-3">
        <h2 className="text-sm font-semibold text-slate-300 uppercase tracking-wider">{t("marketOverview")}</h2>
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3">
          {indices.map((idx: any) => (
            <div key={idx.symbol} className="rounded-xl border border-terminal-border bg-terminal-surface p-4">
              <div className="text-xs text-slate-400 font-medium">{idx.symbol}</div>
              <div className="text-lg font-mono font-bold mt-1">
                {idx.ltp !== null && idx.ltp !== undefined ? `₹${Number(idx.ltp).toLocaleString("en-IN")}` : "—"}
              </div>
              <div className="mt-2 flex items-center justify-between text-[11px] font-mono">
                <span className={idx.percentage_change > 0 ? "text-emerald-400" : idx.percentage_change < 0 ? "text-red-400" : "text-slate-500"}>
                  {idx.percentage_change !== null && idx.percentage_change !== undefined ? `${idx.percentage_change}%` : "DATA UNAVAILABLE"}
                </span>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Main Chart + Global Markets */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-slate-300">NIFTY 50 • 15m Chart</h2>
            <span className="text-xs font-mono text-slate-500">Lightweight Charts</span>
          </div>
          <CandlestickChart candles={[]} symbol="NIFTY 50" />
        </div>

        <div className="space-y-3">
          <h2 className="text-sm font-semibold text-slate-300 uppercase tracking-wider">{t("globalMarkets")}</h2>
          <div className="rounded-xl border border-terminal-border bg-terminal-surface divide-y divide-terminal-border">
            {globals.map((g: any) => (
              <div key={g.symbol} className="px-4 py-2.5 flex items-center justify-between text-xs">
                <span className="font-medium text-slate-200">{g.symbol}</span>
                <span className="font-mono text-slate-400">
                  {g.ltp !== null && g.ltp !== undefined ? g.ltp : "DATA UNAVAILABLE"}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* C. Market Statistics */}
      <section className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {["Market Breadth (Adv / Dec)", "Top Gainers & Losers", "Unusual Volume & Sector Performance"].map((title) => (
          <div key={title} className="rounded-xl border border-terminal-border bg-terminal-surface p-4">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-300">{title}</h3>
            <p className="text-xs text-slate-500 mt-3 font-mono">
              DATA UNAVAILABLE — Connect a licensed NSE market feed to stream breadth, turnover, and unusual volume alerts.
            </p>
          </div>
        ))}
      </section>
    </div>
  );
}
