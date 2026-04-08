
"""WebSocket connection manager for notification-service.

This module tracks websocket connections by user and supports both targeted
delivery and broadcast delivery for notification events.
"""

from collections import defaultdict
from typing import Any

from fastapi import WebSocket

from app.core.logger import get_logger

logger = get_logger()


class ConnectionManager:
    """Track websocket connections and send targeted or broadcast messages.

The manager keeps the broadcast set and the per-user connection map in sync so
notification events can reach the correct recipients.
"""

    def __init__(self) -> None:
        """Initialize the connection registries.

    The manager starts with empty sets and fills them as clients connect.
    """
        self._user_sockets: dict[int, set[WebSocket]] = defaultdict(set)
        self._broadcast_sockets: set[WebSocket] = set()

    async def connect(self, websocket: WebSocket, user_id: int | None) -> None:
        """Accept a websocket and register it for broadcast and user delivery.

    Anonymous sockets still receive broadcasts, while authenticated sockets are
    also indexed under their user ID.
    """
        await websocket.accept()
        self._broadcast_sockets.add(websocket)
        if user_id is not None:
            self._user_sockets[user_id].add(websocket)
        logger.debug(
            "WebSocket connected",
            extra={
                "user_id": str(user_id) if user_id is not None else "anonymous",
                "total": str(len(self._broadcast_sockets)),
            },
        )

    def disconnect(self, websocket: WebSocket) -> None:
        """Remove a websocket from all tracking sets.

    This cleanup keeps stale sockets from lingering after the client disconnects.
    """
        self._broadcast_sockets.discard(websocket)
        disconnected_user_id: int | None = None
        for candidate_user_id, sockets in self._user_sockets.items():
            if websocket in sockets and disconnected_user_id is None:
                disconnected_user_id = candidate_user_id
            sockets.discard(websocket)
        logger.debug(
            "WebSocket disconnected",
            extra={
                "user_id": str(disconnected_user_id) if disconnected_user_id is not None else "anonymous",
                "total": str(len(self._broadcast_sockets)),
            },
        )

    async def send_to_user(self, user_id: int, message: dict[str, Any]) -> None:
        """Send a message to all sockets registered for one user.

    Dead sockets are removed on the fly so a bad connection does not block the
    rest of the user's active sessions.
    """
        sockets = list(self._user_sockets.get(user_id, set()))
        dead: list[WebSocket] = []
        for ws in sockets:
            try:
                await ws.send_json(message)
            except Exception:
                logger.warning("Dead socket removed", extra={"user_id": str(user_id)})
                dead.append(ws)
        for ws in dead:
            self._user_sockets[user_id].discard(ws)
            self._broadcast_sockets.discard(ws)

    async def broadcast(self, message: dict[str, Any]) -> None:
        """Broadcast a message to every connected websocket.

    Broadcast delivery is best-effort, so failed sockets are dropped and the rest
    of the room still receives the message.
    """
        sockets = list(self._broadcast_sockets)
        dead: list[WebSocket] = []
        for ws in sockets:
            try:
                await ws.send_json(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self._broadcast_sockets.discard(ws)
            for user_sockets in self._user_sockets.values():
                user_sockets.discard(ws)
