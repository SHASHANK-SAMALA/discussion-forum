
"""Notification persistence helpers.

This repository owns the notification read-model. It creates rows, lists the
unread inbox for a user, and updates read state in a single place.
"""

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notification import Notification


class NotificationRepository:
    """Read and update notification rows in the database.

The class keeps notification persistence thin and predictable so the service
layer can focus on event handling and websocket fan-out.
"""

    async def create(self, notification: Notification, db: AsyncSession) -> Notification:
        """Insert a new notification and return the persisted row.

    The row is refreshed before it is returned so generated timestamps and IDs are
    available to the caller immediately.
    """
        db.add(notification)
        await db.commit()
        await db.refresh(notification)
        return notification

    async def list_for_user(self, user_id: int, db: AsyncSession, limit: int = 50) -> list[Notification]:
        """Return unread notifications for a specific user.

    The query only selects unread rows and caps the result size so the inbox view
    stays small and predictable.
    """
        result = await db.execute(
            select(Notification)
            .where(Notification.user_id == user_id)
            .where(Notification.read.is_(False))
            .order_by(Notification.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def mark_read(self, user_id: int, notification_id: int, db: AsyncSession) -> None:
        """Mark one notification as read for a given user.

    The user filter ensures one account cannot mark a notification that belongs to
    someone else.
    """
        await db.execute(
            update(Notification)
            .where(Notification.user_id == user_id)
            .where(Notification.id == notification_id)
            .values(read=True)
        )
        await db.commit()

    async def mark_all_read(self, user_id: int, db: AsyncSession) -> None:
        """Mark all notifications for a given user as read.

    This bulk update is used when the UI clears the whole inbox in one action.
    """
        await db.execute(update(Notification).where(Notification.user_id == user_id).values(read=True))
        await db.commit()

