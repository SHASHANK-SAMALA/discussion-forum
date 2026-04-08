"""Auth-service schema package."""

from app.schemas.auth import ChangePasswordRequest, LoginRequest, TokenResponse
from app.schemas.user import UserCreate, UserResponse, UserUpdate

__all__ = ["UserCreate", "UserResponse", "UserUpdate", "LoginRequest", "TokenResponse", "ChangePasswordRequest"]
