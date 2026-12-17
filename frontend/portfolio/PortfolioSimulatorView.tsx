"use client";
import React from "react";
import { useI18n } from "@/hooks/useI18n";

export function PortfolioSimulatorView() {
  const { t } = useI18n();
  return (
    <div className="space-y-5">
      <h1 className="text-xl font-bold">{t("virtualPortfolio")}</h1>
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="rounded-xl border border-terminal-border bg-terminal-surface p-4">
          <div className="text-xs text-slate-400">Virtual Capital</div>
          <div className="text-xl font-mono font-bold mt-1">₹10,00,000.00</div>
        </div>
        <div className="rounded-xl border border-terminal-border bg-terminal-surface p-4">
          <div className="text-xs text-slate-400">Daily Loss Limit</div>
          <div className="text-xl font-mono font-bold mt-1 text-amber-400">₹25,000.00</div>
        </div>
        <div className="rounded-xl border border-terminal-border bg-terminal-surface p-4">
          <div className="text-xs text-slate-400">Live Order Execution</div>
          <div className="text-xl font-mono font-bold mt-1 text-red-400">DISABLED</div>
        </div>
      </div>
    </div>
  );
}
