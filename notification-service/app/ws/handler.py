"""WebSocket endpoint for notification delivery."""

from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect

from app.services.auth import get_user_id_from_token

router = APIRouter()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, token: str | None = Query(default=None)):
    """Connect the client to the notification websocket channel."""
    user_id = get_user_id_from_token(token)
    manager = websocket.app.state.connection_manager
    await manager.connect(websocket, user_id)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
