from collections import defaultdict
from typing import Any

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        self._connections: dict[str, set[WebSocket]] = defaultdict(set)

    async def connect(self, channel_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections[channel_id].add(websocket)

    def disconnect(self, channel_id: str, websocket: WebSocket) -> None:
        self._connections[channel_id].discard(websocket)

    async def broadcast(self, channel_id: str, payload: dict[str, Any]) -> None:
        dead: list[WebSocket] = []
        for ws in self._connections.get(channel_id, set()):
            try:
                await ws.send_json(payload)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self._connections[channel_id].discard(ws)


manager = ConnectionManager()
