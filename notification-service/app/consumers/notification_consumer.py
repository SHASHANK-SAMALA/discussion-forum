"""Redis stream consumer for notification events.

The consumer reads the forum event stream, hands messages to the notification
service, and dead-letters failures so the main stream keeps moving.
"""

import asyncio
import json
from typing import Any

from fastapi import FastAPI

from app.core.logger import get_logger
from app.core.redis_client import RedisClientSingleton
from app.services.notification_service import NotificationService

logger = get_logger()


class NotificationConsumer:
    """Consume forum events and dispatch notification or broadcast actions.

The consumer owns the Redis polling loop and the message-level retry handling.
The service layer still performs the actual persistence and websocket work.
"""

    STREAM_NAME = "forum:events"
    DEAD_LETTER_STREAM = "forum:events:dead-letter"
    GROUP_NAME = "notification-group"
    CONSUMER_NAME = "notification-consumer-1"

    def __init__(self, app: FastAPI, notification_service: NotificationService) -> None:
        """Store the app context, notification service, and Redis client.

    Those dependencies give the consumer access to the database session factory,
    the notification service, and the stream connection it polls.
    """
        self.app = app
        self.notification_service = notification_service
        self.redis = RedisClientSingleton.get_client()

    def _decode_message_fields(self, fields: dict[str, Any]) -> dict[str, Any] | None:
        """Decode the JSON payload stored in a Redis stream message.

    Redis stores field values as byte strings, so the consumer normalizes the
    payload before handing it to the service layer.
    """
        raw_data = fields.get("data")
        if not isinstance(raw_data, str):
            return None
        try:
            return json.loads(raw_data)
        except Exception:
            return None

    async def _delivery_count(self, message_id: str) -> int:
        """Return how many times a message has been delivered to the group.

    The delivery count is used to decide when a message should move to the
    dead-letter stream instead of being retried again.
    """
        pending = await self.redis.xpending_range(
            self.STREAM_NAME,
            self.GROUP_NAME,
            min=message_id,
            max=message_id,
            count=1,
        )
        if not pending:
            return 0

        row = pending[0]
        if isinstance(row, dict):
            return int(row.get("times_delivered", 0) or 0)
        return 0

    async def _read_and_process(self, stream_id: str, block_ms: int | None = None) -> bool:
        """Read stream messages for the given cursor and process each one.

    The method wraps each message in its own database session and acknowledges the
    message only after the handler succeeds.
    """
        kwargs: dict[str, Any] = {"count": 10}
        if block_ms is not None:
            kwargs["block"] = block_ms
        else:
            kwargs["block"] = 1000

        entries = await self.redis.xreadgroup(
            self.GROUP_NAME,
            self.CONSUMER_NAME,
            {self.STREAM_NAME: stream_id},
            **kwargs,
        )
        if not entries:
            return False

        for _, messages in entries:
            for message_id, fields in messages:
                payload = self._decode_message_fields(fields)
                if payload is None:
                    logger.error("Invalid stream payload", extra={"message_id": message_id})
                    await self.redis.xack(self.STREAM_NAME, self.GROUP_NAME, message_id)
                    continue

                try:
                    logger.debug(
                        "Redis stream consume",
                        extra={"event_type": str(payload.get("type") or "unknown"), "message_id": message_id},
                    )
                    await self.notification_service.process_event(payload, self.app)
                    await self.redis.xack(self.STREAM_NAME, self.GROUP_NAME, message_id)
                    logger.debug("Redis stream ack", extra={"message_id": message_id})
                except Exception as exc:
                    logger.error("Failed to process stream message", extra={"message_id": message_id}, exc_info=exc)
                    attempts = await self._delivery_count(message_id)
                    if attempts >= 3:
                        await self.redis.xadd(
                            self.DEAD_LETTER_STREAM,
                            {
                                "original_id": message_id,
                                "type": str(payload.get("type") or "unknown"),
                                "data": json.dumps(payload),
                            },
                        )
                        await self.redis.xack(self.STREAM_NAME, self.GROUP_NAME, message_id)
                        logger.error(
                            "Moved stream message to dead-letter",
                            extra={"message_id": message_id, "attempts": str(attempts)},
                        )
        return True

    async def start(self) -> None:
        """Create the consumer group and keep polling the Redis stream forever.

    Startup creates the group if needed, then the loop keeps polling in small
    batches so the service stays responsive under load.
    """
        try:
            await self.redis.xgroup_create(self.STREAM_NAME, self.GROUP_NAME, id="$", mkstream=True)
            logger.info(
                "Redis consumer group ready",
                extra={"group": self.GROUP_NAME, "stream": self.STREAM_NAME},
            )
        except Exception as exc:
            if "BUSYGROUP" not in str(exc):
                raise

        while True:
            try:
                await self._read_and_process("0", block_ms=1)
                await self._read_and_process(">", block_ms=5000)
            except Exception as exc:
                logger.error("Notification consumer error", exc_info=exc)
                await asyncio.sleep(1)
