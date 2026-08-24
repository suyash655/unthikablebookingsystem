from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.websocket.manager import manager
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

@router.websocket("/shows/{show_id}/live")
async def websocket_endpoint(websocket: WebSocket, show_id: str):
    await manager.connect(websocket, show_id)
    try:
        while True:
            data = await websocket.receive_text()
            # We don't really expect clients to send messages, but we keep the loop open
            # to detect disconnects or handle pings
    except WebSocketDisconnect:
        manager.disconnect(websocket, show_id)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket, show_id)
