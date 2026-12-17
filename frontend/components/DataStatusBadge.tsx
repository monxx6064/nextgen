"use client";
import React from "react";

interface Props {
  status: string;
  source?: string;
  timestamp?: string | null;
}

export function DataStatusBadge({ status, source, timestamp }: Props) {
  const color =
    status === "LIVE"
      ? "bg-emerald-500/15 text-emerald-400 border-emerald-500/40"
      : status === "DELAYED_DATA" || status === "HISTORICAL_DATA"
      ? "bg-amber-500/15 text-amber-400 border-amber-500/40"
      : "bg-red-500/15 text-red-400 border-red-500/40";

  return (
    <div className="inline-flex flex-wrap items-center gap-2 text-xs">
      <span className={`px-2 py-0.5 rounded border font-mono font-semibold ${color}`}>
        {status.replace(/_/g, " ")}
      </span>
      {source && <span className="text-slate-400">Source: {source}</span>}
      {timestamp && <span className="text-slate-500 font-mono">{timestamp.slice(0, 19).replace("T", " ")} IST</span>}
    </div>
  );
}
