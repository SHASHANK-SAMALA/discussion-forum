
"""User request and response schemas."""

from pydantic import BaseModel, ConfigDict


class UserCreate(BaseModel):
    """Payload used when creating a new account."""

    email: str
    username: str
    password: str


class UserUpdate(BaseModel):
    """Editable profile fields for the current user."""

    username: str | None = None
    name: str | None = None
    avatar_url: str | None = None
    bio: str | None = None


class UserResponse(BaseModel):
    """Public user representation returned by the API."""

    id: int
    email: str
    username: str
    name: str | None = None
    avatar_url: str | None = None
    bio: str | None = None
    role: str
    is_active: bool
    created_at: str | None = None

    model_config = ConfigDict(from_attributes=True)


class UserSuggestion(BaseModel):
    """Lightweight user summary used by suggestion endpoints."""

    id: int
    username: str
    name: str | None = None
    avatar_url: str | None = None

    model_config = ConfigDict(from_attributes=True)


class UserDeleteRequest(BaseModel):
    """Password confirmation payload for account deletion."""

    password: str
