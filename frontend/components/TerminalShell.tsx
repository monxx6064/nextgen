"use client";
import React, { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Activity, BarChart3, Briefcase, Filter, Globe, Layers, Newspaper,
  Settings, ShieldAlert, Sliders, Sun, Moon, TrendingUp, Languages,
} from "lucide-react";
import { useI18n } from "@/hooks/useI18n";

const NAV_ITEMS = [
  { href: "/", key: "navDashboard", icon: Activity },
  { href: "/market", key: "navMarket", icon: Globe },
  { href: "/nifty", key: "navNifty", icon: TrendingUp },
  { href: "/screener", key: "navScreener", icon: Filter },
  { href: "/signals", key: "navSignals", icon: ShieldAlert },
  { href: "/strategies", key: "navStrategies", icon: Sliders },
  { href: "/backtesting", key: "navBacktesting", icon: BarChart3 },
  { href: "/news", key: "navNews", icon: Newspaper },
  { href: "/portfolio", key: "navPortfolio", icon: Briefcase },
  { href: "/settings", key: "navSettings", icon: Settings },
];

export function TerminalShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const { lang, setLang, t } = useI18n();
  const [dark, setDark] = useState(true);

  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
  }, [dark]);

  useEffect(() => {
    if ("serviceWorker" in navigator) {
      navigator.serviceWorker.register("/sw.js").catch(() => {});
    }
  }, []);

  return (
    <div className="min-h-screen bg-terminal-bg text-slate-100 flex flex-col">
      {/* Signals-Only Safety Banner */}
      <div className="bg-amber-500/10 border-b border-amber-500/30 px-4 py-1.5 text-center text-[11px] font-mono text-amber-300 tracking-wide">
        {t("signalsOnlyBanner")}
      </div>

      {/* Top Navigation */}
      <header className="sticky top-0 z-30 border-b border-terminal-border bg-terminal-surface/95 backdrop-blur px-4 py-3 flex items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-emerald-500/15 border border-emerald-500/40 flex items-center justify-center">
            <Layers className="w-4 h-4 text-emerald-400" />
          </div>
          <div>
            <span className="font-semibold tracking-tight text-sm md:text-base">{t("brand")}</span>
            <span className="ml-2 hidden sm:inline-block text-[10px] font-mono px-1.5 py-0.5 rounded bg-slate-800 text-slate-300">
              NSE • IST
            </span>
          </div>
        </div>

        <nav className="hidden xl:flex items-center gap-1">
          {NAV_ITEMS.map(({ href, key }) => {
            const active = pathname === href;
            return (
              <Link
                key={href}
                href={href}
                className={`px-2.5 py-1.5 rounded-md text-xs font-medium transition ${
                  active ? "bg-blue-600/20 text-blue-300 border border-blue-500/40" : "text-slate-400 hover:text-slate-100 hover:bg-slate-800/60"
                }`}
              >
                {t(key)}
              </Link>
            );
          })}
        </nav>

        <div className="flex items-center gap-2">
          <button
            onClick={() => setLang(lang === "en" ? "gu" : "en")}
            className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-md border border-terminal-border bg-terminal-elevated text-xs hover:border-blue-500/50"
            title="Switch Language (English / Gujarati)"
          >
            <Languages className="w-3.5 h-3.5 text-blue-400" />
            <span>{lang === "en" ? "ગુજરાતી" : "English"}</span>
          </button>
          <button
            onClick={() => setDark(!dark)}
            className="p-1.5 rounded-md border border-terminal-border bg-terminal-elevated hover:border-blue-500/50"
            aria-label="Toggle theme"
          >
            {dark ? <Sun className="w-4 h-4 text-amber-300" /> : <Moon className="w-4 h-4 text-slate-300" />}
          </button>
        </div>
      </header>

      <div className="flex flex-1">
        {/* Desktop Sidebar */}
        <aside className="hidden md:flex xl:hidden w-56 flex-col border-r border-terminal-border bg-terminal-surface p-3 gap-1">
          {NAV_ITEMS.map(({ href, key, icon: Icon }) => {
            const active = pathname === href;
            return (
              <Link
                key={href}
                href={href}
                className={`flex items-center gap-2.5 px-3 py-2 rounded-lg text-xs font-medium ${
                  active ? "bg-blue-600/20 text-blue-300" : "text-slate-400 hover:bg-slate-800/60 hover:text-white"
                }`}
              >
                <Icon className="w-4 h-4" />
                {t(key)}
              </Link>
            );
          })}
        </aside>

        <main className="flex-1 p-4 md:p-6 pb-24 md:pb-8 max-w-[1600px] w-full mx-auto">{children}</main>
      </div>

      {/* Android Mobile Bottom Navigation */}
      <nav className="md:hidden fixed bottom-0 inset-x-0 z-40 bg-terminal-surface/95 backdrop-blur border-t border-terminal-border grid grid-cols-5 py-2 px-1">
        {[
          { href: "/", key: "navDashboard", icon: Activity },
          { href: "/nifty", key: "navNifty", icon: TrendingUp },
          { href: "/signals", key: "navSignals", icon: ShieldAlert },
          { href: "/screener", key: "navScreener", icon: Filter },
          { href: "/portfolio", key: "navPortfolio", icon: Briefcase },
        ].map(({ href, key, icon: Icon }) => {
          const active = pathname === href;
          return (
            <Link key={href} href={href} className={`flex flex-col items-center gap-1 text-[10px] ${active ? "text-blue-400" : "text-slate-400"}`}>
              <Icon className="w-4 h-4" />
              <span className="truncate max-w-[68px]">{t(key)}</span>
            </Link>
          );
        })}
      </nav>
    </div>
  );
}
