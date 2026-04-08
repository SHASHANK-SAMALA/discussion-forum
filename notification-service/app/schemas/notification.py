
"""Notification request and response schemas."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class NotificationResponse(BaseModel):
    id: int
    user_id: int
    kind: str
    message: str
    actor_id: int | None = None
    actor_name: str | None = None
    post_id: int | None = None
    comment_id: int | None = None
    read: bool
    payload: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime

    class Config:
        from_attributes = True


class NotificationListResponse(BaseModel):
    items: list[NotificationResponse]


class MarkReadRequest(BaseModel):
    notification_id: int

