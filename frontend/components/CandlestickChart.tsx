"use client";
import React, { useEffect, useRef } from "react";
import { createChart, ColorType } from "lightweight-charts";

export interface CandlePoint {
  timestamp: string;
  open: number;
  high: number;
  low: number;
  close: number;
}

export function CandlestickChart({ candles, symbol }: { candles: CandlePoint[]; symbol: string }) {
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!containerRef.current || candles.length === 0) return;
    const chart = createChart(containerRef.current, {
      layout: {
        background: { type: ColorType.Solid, color: "#11151d" },
        textColor: "#94a3b8",
      },
      grid: {
        vertLines: { color: "#1e293b" },
        horzLines: { color: "#1e293b" },
      },
      width: containerRef.current.clientWidth,
      height: 340,
    });
    const series = chart.addCandlestickSeries({
      upColor: "#10b981",
      downColor: "#ef4444",
      borderVisible: false,
      wickUpColor: "#10b981",
      wickDownColor: "#ef4444",
    });
    series.setData(
      candles.map((c) => ({
        time: Math.floor(new Date(c.timestamp).getTime() / 1000) as any,
        open: c.open,
        high: c.high,
        low: c.low,
        close: c.close,
      }))
    );
    chart.timeScale().fitContent();
    return () => chart.remove();
  }, [candles]);

  if (candles.length === 0) {
    return (
      <div className="h-[340px] rounded-xl border border-terminal-border bg-terminal-surface flex flex-col items-center justify-center p-6 text-center">
        <p className="text-amber-400 font-mono text-sm font-semibold">DATA UNAVAILABLE — {symbol}</p>
        <p className="text-slate-400 text-xs mt-2 max-w-md">
          No verified OHLCV candles are currently loaded. Connect a licensed NSE market data provider or load historical CSV candles to render candlestick charts.
        </p>
      </div>
    );
  }

  return <div ref={containerRef} className="w-full rounded-xl overflow-hidden border border-terminal-border" />;
}
