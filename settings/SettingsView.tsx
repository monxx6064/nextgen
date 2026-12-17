"use client";
import React from "react";

export function SettingsView() {
  return (
    <div className="space-y-5">
      <h1 className="text-xl font-bold">Settings & Data Provider Configuration</h1>
      <div className="rounded-xl border border-terminal-border bg-terminal-surface p-5 space-y-3 text-xs text-slate-300">
        <p><strong>Broker Integration:</strong> None required (optional read-only market data adapter only).</p>
        <p><strong>Order Execution:</strong> Strictly disabled at backend and UI layers.</p>
        <p><strong>API Keys Security:</strong> Never stored in frontend code; configure licensed market data credentials exclusively in backend <code>.env</code>.</p>
      </div>
    </div>
  );
}
