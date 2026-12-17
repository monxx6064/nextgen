from __future__ import annotations

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from app.core.security import decode_access_token
from app.providers.base import now_ist_iso
from app.providers.registry import active_provider
from app.websocket.manager import ws_manager

router = APIRouter()


async def _authenticate_ws(websocket: WebSocket, token: str | None) -> dict | None:
    if not token:
        await websocket.close(code=4401, reason="Missing access token")
        return None
    payload = decode_access_token(token)
    if not payload:
        await websocket.close(code=4401, reason="Invalid or expired token")
        return None
    return payload


@router.websocket("/ws/market")
async def ws_market(websocket: WebSocket, token: str | None = Query(default=None)) -> None:
    user = await _authenticate_ws(websocket, token)
    if not user:
        return
    await ws_manager.connect("market", websocket)
    try:
        await websocket.send_json({
            "event": "connected",
            "channel": "market",
            "provider": active_provider.health(),
            "timestamp": now_ist_iso(),
        })
        while True:
            msg = await websocket.receive_json()
            if msg.get("action") == "ping":
                await websocket.send_json({"event": "pong", "timestamp": now_ist_iso()})
            elif msg.get("action") == "subscribe":
                symbols = [str(s).upper() for s in msg.get("symbols", [])]
                await websocket.send_json({
                    "event": "subscribed",
                    "symbols": symbols,
                    "data_status": active_provider.health()["data_freshness"],
                    "timestamp": now_ist_iso(),
                })
    except WebSocketDisconnect:
        ws_manager.disconnect("market", websocket)


@router.websocket("/ws/signals")
async def ws_signals(websocket: WebSocket, token: str | None = Query(default=None)) -> None:
    user = await _authenticate_ws(websocket, token)
    if not user:
        return
    await ws_manager.connect("signals", websocket)
    try:
        await websocket.send_json({"event": "connected", "channel": "signals", "timestamp": now_ist_iso()})
        while True:
            msg = await websocket.receive_json()
            if msg.get("action") == "ping":
                await websocket.send_json({"event": "pong", "timestamp": now_ist_iso()})
    except WebSocketDisconnect:
        ws_manager.disconnect("signals", websocket)


@router.websocket("/ws/notifications")
async def ws_notifications(websocket: WebSocket, token: str | None = Query(default=None)) -> None:
    user = await _authenticate_ws(websocket, token)
    if not user:
        return
    await ws_manager.connect("notifications", websocket)
    try:
        await websocket.send_json({"event": "connected", "channel": "notifications", "timestamp": now_ist_iso()})
        while True:
            msg = await websocket.receive_json()
            if msg.get("action") == "ping":
                await websocket.send_json({"event": "pong", "timestamp": now_ist_iso()})
    except WebSocketDisconnect:
        ws_manager.disconnect("notifications", websocket)
