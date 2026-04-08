
"""Authentication request and response schemas."""

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    """Login payload submitted by the client."""

    email: str
    password: str


class TokenResponse(BaseModel):
    """Response body containing an access token."""

    access_token: str
    token_type: str = "bearer"


class ChangePasswordRequest(BaseModel):
    """Payload used when changing the current password."""

    current_password: str = Field(..., min_length=1, max_length=200)
    new_password: str = Field(..., min_length=6, max_length=200)
