from __future__ import annotations

from typing import Dict, Set
from fastapi import WebSocket


class ChannelConnectionManager:
    def __init__(self) -> None:
        self.channels: Dict[str, Set[WebSocket]] = {
            "market": set(),
            "signals": set(),
            "notifications": set(),
        }

    async def connect(self, channel: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.channels.setdefault(channel, set()).add(websocket)

    def disconnect(self, channel: str, websocket: WebSocket) -> None:
        self.channels.get(channel, set()).discard(websocket)

    async def broadcast(self, channel: str, message: dict) -> None:
        dead: list[WebSocket] = []
        for ws in list(self.channels.get(channel, set())):
            try:
                await ws.send_json(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(channel, ws)


ws_manager = ChannelConnectionManager()
