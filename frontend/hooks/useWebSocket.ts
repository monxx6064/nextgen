"use client";
import { useEffect, useRef, useState } from "react";
import { getStoredToken } from "@/services/api";

const WS_BASE = process.env.NEXT_PUBLIC_WS_BASE_URL || "ws://localhost:8000/ws";

export function useMarketWebSocket(channel: "market" | "signals" | "notifications") {
  const [status, setStatus] = useState<"DISCONNECTED" | "CONNECTED">("DISCONNECTED");
  const [lastMessage, setLastMessage] = useState<any>(null);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    const token = getStoredToken();
    if (!token) return;

    let retry = 0;
    let timer: ReturnType<typeof setTimeout> | null = null;
    let active = true;

    const connect = () => {
      if (!active) return;
      const ws = new WebSocket(`${WS_BASE}/${channel}?token=${encodeURIComponent(token)}`);
      wsRef.current = ws;
      ws.onopen = () => {
        retry = 0;
        setStatus("CONNECTED");
      };
      ws.onmessage = (ev) => {
        try {
          setLastMessage(JSON.parse(ev.data));
        } catch {
          // ignore malformed frames
        }
      };
      ws.onclose = () => {
        setStatus("DISCONNECTED");
        if (active) {
          retry += 1;
          const delay = Math.min(30000, Math.pow(2, retry) * 1000);
          timer = setTimeout(connect, delay);
        }
      };
    };

    connect();
    return () => {
      active = false;
      if (timer) clearTimeout(timer);
      wsRef.current?.close();
    };
  }, [channel]);

  return { status, lastMessage };
}
