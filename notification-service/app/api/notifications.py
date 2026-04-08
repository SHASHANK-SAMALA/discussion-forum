"""Notification API endpoints.

The notification API exposes the read-model for the UI. It reads the user
identity from the token, fetches persisted rows, and marks items as read.
"""

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.notification import MarkReadRequest, NotificationListResponse
from app.services.auth import get_user_id_from_token
from app.services.notification_service import notification_to_response

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("", response_model=NotificationListResponse)
async def list_notifications(
    request: Request,
    token: str | None = Query(default=None),
    authorization: str | None = Header(default=None),
    db: AsyncSession = Depends(get_db),
):
    """Return unread notifications for the current user.

When the token cannot be resolved, the endpoint returns an empty list instead
of failing the request.
"""
    user_id = get_user_id_from_token(authorization or token)
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid or missing token")

    repo = request.app.state.notification_repository
    items = await repo.list_for_user(user_id, db)
    return NotificationListResponse(items=[notification_to_response(item) for item in items])


@router.post("/mark-all-read")
async def mark_all_read(
    request: Request,
    token: str | None = Query(default=None),
    authorization: str | None = Header(default=None),
    db: AsyncSession = Depends(get_db),
):
    """Mark all notifications for the current user as read.

This is a bulk state change used by the UI when the user clears the inbox.
"""
    user_id = get_user_id_from_token(authorization or token)
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid or missing token")

    repo = request.app.state.notification_repository
    await repo.mark_all_read(user_id, db)
    return {"ok": True}


@router.post("/mark-read")
async def mark_read(
    payload: MarkReadRequest,
    request: Request,
    token: str | None = Query(default=None),
    authorization: str | None = Header(default=None),
    db: AsyncSession = Depends(get_db),
):
    """Mark one notification as read for the current user.

The handler only touches rows owned by the authenticated user so one client
cannot mutate another user's inbox.
"""
    user_id = get_user_id_from_token(authorization or token)
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid or missing token")

    repo = request.app.state.notification_repository
    await repo.mark_read(user_id, int(payload.notification_id), db)
    return {"ok": True}
