"""Notification processing and websocket dispatch logic.

This service turns consumed events into persisted notifications and websocket
messages. It is the bridge between the Redis stream, the database, and the UI.
"""

import json
from typing import Any

from fastapi import FastAPI

from app.core.logger import get_logger
from app.core.request_context import set_request_id
from app.models.notification import Notification
from app.repositories.notification_repository import NotificationRepository
from app.schemas.notification import NotificationResponse
from app.ws.manager import ConnectionManager

logger = get_logger()


def notification_to_response(notification: Notification) -> NotificationResponse:
    """Convert a notification ORM object into an API response schema.

The conversion stays in one place so the API and websocket code reuse the
same response shape.
"""
    payload = {}
    if notification.payload_json:
        try:
            payload = json.loads(notification.payload_json)
        except Exception:
            payload = {}
    return NotificationResponse(
        id=notification.id,
        user_id=notification.user_id,
        kind=notification.kind,
        message=notification.message,
        actor_id=notification.actor_id,
        actor_name=notification.actor_name,
        post_id=notification.post_id,
        comment_id=notification.comment_id,
        read=notification.read,
        payload=payload,
        created_at=notification.created_at,
    )


class NotificationService:
    """Persist notification events and push them to websocket clients.

The class stores incoming events, converts them to database rows, and delivers
the resulting payload to the targeted websocket connections.
"""

    def __init__(self, repository: NotificationRepository, manager: ConnectionManager) -> None:
        """Store the notification repository and websocket manager.

    The two dependencies let the service persist notifications and immediately
    fan them out to the connected client sessions.
    """
        self.repository = repository
        self.manager = manager

    async def process_event(self, payload: dict[str, Any], app: FastAPI) -> None:
        """Handle one event from the Redis stream.

    The method is the main dispatch point for notification, comment, and post
    events coming out of the consumer group.
    """
        event_type = payload.get("type")
        data = payload.get("data") or {}
        user_id = payload.get("user_id")

        request_id = payload.get("request_id")
        if isinstance(request_id, str) and request_id:
            set_request_id(request_id)

        if event_type == "notification" and isinstance(user_id, int):
            try:
                async with app.state.db_session_factory() as db:
                    notification = Notification(
                        user_id=user_id,
                        kind=str(data.get("kind") or "generic"),
                        message=str(data.get("message") or "New notification"),
                        actor_id=data.get("actor_id"),
                        actor_name=data.get("actor_name"),
                        post_id=data.get("post_id"),
                        comment_id=data.get("comment_id"),
                        payload_json=json.dumps(data),
                        read=False,
                    )
                    created = await self.repository.create(notification, db)
                    logger.debug(
                        "Redis stream consume",
                        extra={
                            "event_type": "notification",
                            "notification_id": str(created.id),
                            "user_id": str(user_id),
                        },
                    )

                    await self.manager.send_to_user(
                        user_id,
                        {"type": "notification", "data": notification_to_response(created).model_dump()},
                    )
                    logger.debug(
                        "WebSocket notification dispatched",
                        extra={"user_id": str(user_id), "kind": created.kind},
                    )
            except Exception as exc:
                logger.error(
                    "Failed to process notification event",
                    extra={"user_id": str(user_id) if user_id is not None else "unknown"},
                    exc_info=exc,
                )
            return

        if event_type in {
            "new_post",
            "new_comment",
            "comment_updated",
            "comment_deleted",
            "vote_update",
            "post_updated",
            "post_deleted",
        }:
            logger.debug("Redis stream consume", extra={"event_type": event_type, "broadcast": "true"})
            await self.manager.broadcast({"type": event_type, "data": data})
