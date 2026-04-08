
"""Password hashing and JWT helpers for auth-service."""

from datetime import UTC, datetime, timedelta

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class TokenDecodeError(Exception):
    """Raised when a token cannot be decoded or verified."""

    pass


def hash_password(password: str) -> str:
    """Hash a plain-text password for storage."""
    return pwd_context.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Check whether a plain-text password matches the stored hash."""
    return pwd_context.verify(password, hashed_password)


def create_access_token(user_id: int, role: str, username: str | None = None) -> str:
    """Create a signed access token for the given user."""
    expires_at = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {"sub": str(user_id), "role": role, "type": "access", "exp": expires_at}
    if username:
        payload["username"] = username
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def create_refresh_token(user_id: int, role: str, username: str | None = None) -> str:
    """Create a signed refresh token for the given user."""
    expires_at = datetime.now(UTC) + timedelta(days=settings.refresh_token_expire_days)
    payload = {"sub": str(user_id), "role": role, "type": "refresh", "exp": expires_at}
    if username:
        payload["username"] = username
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def decode_token(token: str) -> dict:
    """Decode and validate a JWT using the configured secret and algorithm."""
    try:
        return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    except JWTError as exc:
        raise TokenDecodeError("Invalid or expired token") from exc
