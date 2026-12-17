const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000/api/v1";

export function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem("nextgen_access_token");
}

export function setStoredTokens(access: string, refresh: string): void {
  if (typeof window === "undefined") return;
  window.localStorage.setItem("nextgen_access_token", access);
  window.localStorage.setItem("nextgen_refresh_token", refresh);
}

export function clearStoredTokens(): void {
  if (typeof window === "undefined") return;
  window.localStorage.removeItem("nextgen_access_token");
  window.localStorage.removeItem("nextgen_refresh_token");
}

export async function apiRequest<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(init.headers as Record<string, string> | undefined),
  };
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }
  const resp = await fetch(`${API_BASE}${path}`, { ...init, headers, cache: "no-store" });
  if (!resp.ok) {
    const errText = await resp.text();
    throw new Error(`API ${resp.status}: ${errText}`);
  }
  return (await resp.json()) as T;
}

export const marketApi = {
  overview: () => apiRequest<any>("/market/overview"),
  indices: () => apiRequest<any[]>("/market/indices"),
  quote: (symbol: string) => apiRequest<any>(`/market/quote/${encodeURIComponent(symbol)}`),
  candles: (symbol: string, timeframe = "15m") =>
    apiRequest<any>(`/market/candles/${encodeURIComponent(symbol)}?timeframe=${timeframe}`),
  volume: (symbol: string) => apiRequest<any>(`/market/volume/${encodeURIComponent(symbol)}`),
  signals: (timeframe = "15m") => apiRequest<any>(`/signals?timeframe=${timeframe}`),
  signalHistory: () => apiRequest<any>("/signals/history"),
  screener: (params = "") => apiRequest<any>(`/screener${params}`),
  stockAnalysis: (symbol: string, timeframe = "15m") =>
    apiRequest<any>(`/stocks/${encodeURIComponent(symbol)}/analysis?timeframe=${timeframe}`),
  optionsChain: (symbol: string) => apiRequest<any>(`/options/chain/${encodeURIComponent(symbol)}`),
  news: (category?: string) =>
    apiRequest<any>(category ? `/news?category=${encodeURIComponent(category)}` : "/news"),
  fiiDii: () => apiRequest<any>("/institutional/fii-dii"),
  strategies: () => apiRequest<any>("/strategies"),
  createStrategy: (body: any) => apiRequest<any>("/strategies", { method: "POST", body: JSON.stringify(body) }),
  runBacktest: (body: any) => apiRequest<any>("/backtest/run", { method: "POST", body: JSON.stringify(body) }),
  portfolio: () => apiRequest<any>("/portfolio"),
  createPaperTrade: (body: any) =>
    apiRequest<any>("/portfolio/paper-trade", { method: "POST", body: JSON.stringify(body) }),
  alerts: () => apiRequest<any>("/alerts"),
  createAlert: (body: any) => apiRequest<any>("/alerts", { method: "POST", body: JSON.stringify(body) }),
};
