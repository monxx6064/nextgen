"""Resilient WebSocket Market Streaming Adapter with exponential backoff & heartbeat monitoring."""
from __future__ import annotations

import asyncio
import json
import logging
from typing import Awaitable, Callable, Optional, Set

logger = logging.getLogger("nextgen.ws_adapter")


class MarketWebSocketStreamAdapter:
    def __init__(
        self,
        ws_url: str,
        on_tick: Callable[[dict], Awaitable[None]],
        token_provider: Optional[Callable[[], Awaitable[str]]] = None,
        heartbeat_interval_sec: float = 15.0,
        max_backoff_sec: float = 60.0,
    ) -> None:
        self.ws_url = ws_url
        self.on_tick = on_tick
        self.token_provider = token_provider
        self.heartbeat_interval_sec = heartbeat_interval_sec
        self.max_backoff_sec = max_backoff_sec
        self.subscribed_symbols: Set[str] = set()
        self._running = False
        self._attempt = 0

    def next_backoff_seconds(self) -> float:
        delay = min(self.max_backoff_sec, float(2 ** min(self._attempt, 6)))
        return delay

    def subscribe(self, symbols: list[str]) -> None:
        for s in symbols:
            self.subscribed_symbols.add(s.upper())

    def stop(self) -> None:
        self._running = False

    async def run(self) -> None:
        if not self.ws_url:
            logger.warning("WebSocket stream URL not configured; stream adapter idle.")
            return
        import websockets  # type: ignore

        self._running = True
        while self._running:
            try:
                headers = {}
                if self.token_provider:
                    token = await self.token_provider()
                    headers["Authorization"] = f"Bearer {token}"
                async with websockets.connect(
                    self.ws_url,
                    additional_headers=headers,
                    ping_interval=self.heartbeat_interval_sec,
                    ping_timeout=self.heartbeat_interval_sec,
                ) as ws:
                    self._attempt = 0
                    if self.subscribed_symbols:
                        await ws.send(json.dumps({"action": "subscribe", "symbols": sorted(self.subscribed_symbols)}))
                    async for raw in ws:
                        if not self._running:
                            break
                        payload = json.loads(raw)
                        await self.on_tick(payload)
            except Exception as exc:
                self._attempt += 1
                delay = self.next_backoff_seconds()
                logger.warning("WS stream disconnected (%s); reconnecting in %.1fs", exc, delay)
                await asyncio.sleep(delay)
