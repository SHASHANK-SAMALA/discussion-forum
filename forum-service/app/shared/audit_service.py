
"""Audit log helper used for important write operations."""

import json
from typing import Any

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logger import get_logger
from app.core.request_context import get_request_id

logger = get_logger()


async def log_audit_event(
    db: AsyncSession,
    *,
    user_id: int,
    action: str,
    resource_type: str,
    resource_id: int,
    details: dict[str, Any] | None = None,
) -> None:
    if db is None:
        return

    payload = dict(details or {})
    request_id = get_request_id()
    if request_id:
        payload["request_id"] = request_id

    try:
        await db.execute(
            text(
                """
                INSERT INTO audit_logs (user_id, action, resource_type, resource_id, details_json)
                VALUES (:user_id, :action, :resource_type, :resource_id, :details_json)
                """
            ),
            {
                "user_id": int(user_id),
                "action": action,
                "resource_type": resource_type,
                "resource_id": int(resource_id),
                "details_json": json.dumps(payload),
            },
        )
    except SQLAlchemyError as exc:
        # Audit failures must not break user-facing write operations.
        await db.rollback()
        logger.warning(
            'Audit write skipped',
            extra={
                'action': action,
                'resource_type': resource_type,
                'resource_id': str(resource_id),
                'error': str(exc),
            },
        )
