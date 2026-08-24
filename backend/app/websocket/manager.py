import asyncio
import json
import logging
from typing import Dict, Set
from fastapi import WebSocket

logger = logging.getLogger(__name__)


class ConnectionManager:
    """
    In-process WebSocket manager.
    Broadcasts directly to connected sockets — no Redis pub/sub required
    for single-instance development. For multi-instance production, swap
    broadcast_to_show to publish via Redis and run start_redis_listener.
    """

    def __init__(self):
        # show_id -> set of active websockets
        self.active_connections: Dict[str, Set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, show_id: str):
        await websocket.accept()
        self.active_connections.setdefault(show_id, set()).add(websocket)
        logger.debug(f"WS connected: show={show_id} total={len(self.active_connections[show_id])}")

    def disconnect(self, websocket: WebSocket, show_id: str):
        if show_id in self.active_connections:
            self.active_connections[show_id].discard(websocket)
            if not self.active_connections[show_id]:
                del self.active_connections[show_id]

    async def broadcast_to_show(self, show_id: str, message: dict):
        """Send message to all WebSocket clients watching this show."""
        connections = self.active_connections.get(show_id, set())
        if not connections:
            return  # nobody watching, skip silently

        payload = json.dumps(message)
        dead: Set[WebSocket] = set()

        for ws in connections:
            try:
                await ws.send_text(payload)
            except Exception as e:
                logger.debug(f"WS send failed (removing): {e}")
                dead.add(ws)

        for ws in dead:
            self.disconnect(ws, show_id)


manager = ConnectionManager()


# No-op stubs kept for compatibility with main.py startup/shutdown hooks
def start_ws_manager():
    pass


async def stop_ws_manager():
    pass
