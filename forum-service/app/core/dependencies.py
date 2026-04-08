
"""Authentication dependencies for forum-service."""

"""Authentication dependencies for forum-service."""

from jose import JWTError, jwt
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.database import get_db
from app.core.exceptions import AppException
from app.core.logger import get_logger

logger = get_logger()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")
optional_oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)


def _decode_local_jwt(token: str) -> dict:
    """Decode and validate an access token signed by auth-service."""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
    except JWTError as exc:
        raise AppException(message='Invalid access token', error_code='TOKEN_INVALID', http_status=401)

    if payload.get('type') != 'access':
        raise AppException(message='Invalid access token', error_code='TOKEN_INVALID', http_status=401)

    return payload


def _user_from_access_payload(payload: dict) -> dict:
    """Normalize token claims into the user shape used by forum endpoints."""
    if payload.get('type') != 'access':
        raise AppException(message='Invalid access token', error_code='TOKEN_INVALID', http_status=401)

    user_id = payload.get('sub')
    if user_id is None:
        raise AppException(message='Invalid access token', error_code='TOKEN_INVALID', http_status=401)

    try:
        numeric_user_id = int(user_id)
    except (TypeError, ValueError) as exc:
        raise AppException(message='Invalid access token', error_code='TOKEN_INVALID', http_status=401) from exc

    return {
        'id': numeric_user_id,
        'role': payload.get('role') or 'member',
        'username': payload.get('username'),
        'name': payload.get('name') or payload.get('username') or f"user-{user_id}",
        'email': payload.get('email'),
    }


async def get_db_session(db: AsyncSession = Depends(get_db)) -> AsyncSession:
    """Return the shared database session dependency."""
    return db


async def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    """Return the current user from a bearer access token."""
    if not token:
        logger.warning("Authentication failed", extra={"reason": "missing_access_token"})
        raise AppException(message='Missing access token', error_code='TOKEN_INVALID', http_status=401)

    try:
        payload = _decode_local_jwt(token)
        return _user_from_access_payload(payload)
    except AppException:
        logger.warning("Authentication failed", extra={"reason": "invalid_access_token"})
        raise


async def get_optional_current_user(token: str | None = Depends(optional_oauth2_scheme)) -> dict | None:
    """Return the current user when a bearer token is present."""
    if not token:
        return None

    try:
        payload = _decode_local_jwt(token)
        return _user_from_access_payload(payload)
    except AppException:
        return None

