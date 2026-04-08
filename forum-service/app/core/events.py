

"""Redis event publishing helpers for forum-service."""

import json
from datetime import datetime
from typing import Any

from app.core.logger import get_logger
from app.core.redis_client import RedisClientSingleton
from app.core.request_context import get_request_id

logger = get_logger()


async def publish_event(event_type: str, data: dict[str, Any], user_id: int | None = None) -> None:
    """Publish a domain event to the forum Redis stream."""
    request_id = get_request_id()
    payload = {
        "type": event_type,
        "data": data,
        "user_id": user_id,
        "request_id": request_id,
        "ts": datetime.utcnow().isoformat() + "Z",
    }
    try:
        client = RedisClientSingleton.get_client()
        message_id = await client.xadd(
            "forum:events",
            {
                "type": event_type,
                "data": json.dumps(payload),
            },
        )
        logger.debug(
            "Redis stream publish",
            extra={"stream": "forum:events", "event_type": event_type, "message_id": str(message_id)},
        )
    except Exception as e:
        logger.error(
            "Redis stream publish failed",
            extra={"stream": "forum:events", "event_type": event_type},
            exc_info=e,
        )


async def notify_user(
    user_id: int,
    kind: str,
    message: str,
    actor_id: int | None = None,
    actor_name: str | None = None,
    post_id: int | None = None,
    comment_id: int | None = None,
    thread_id: str | None = None,
) -> None:
    """Publish a notification event for a specific user."""
    await publish_event(
        "notification",
        {
            "kind": kind,
            "message": message,
            "actor_id": actor_id,
            "actor_name": actor_name,
            "post_id": post_id,
            "comment_id": comment_id,
            "thread_id": thread_id,
        },
        user_id=user_id,
    )

