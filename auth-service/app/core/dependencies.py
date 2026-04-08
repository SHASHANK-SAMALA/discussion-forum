
"""FastAPI dependencies for authentication and authorization."""

from collections.abc import AsyncGenerator

from fastapi import Depends, Header
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.database import get_db_session
from app.core.exceptions import (
    InsufficientPermissionsException,
    InternalServerException,
    TokenInvalidException,
    UserNotFoundException,
)
from app.core.logger import get_logger
from app.core.security import TokenDecodeError, decode_token
from app.repositories.user_repository import UserRepository
from app.services.permission_service import PermissionService

logger = get_logger()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async for session in get_db_session():
        yield session


async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)):
    try:
        payload = decode_token(token)
    except TokenDecodeError as exc:
        logger.warning("Authentication failed", extra={"reason": "invalid_token"})
        raise TokenInvalidException(message="Invalid token") from exc

    if payload.get("type") != "access":
        logger.warning("Authentication failed", extra={"reason": "invalid_access_token_type"})
        raise TokenInvalidException(message="Invalid access token")

    user_id = int(payload.get("sub", 0))
    user_repo = UserRepository(db)
    user = await user_repo.get_by_id(user_id)
    if not user:
        logger.warning("Authentication failed", extra={"reason": "user_not_found", "user_id": str(user_id)})
        raise UserNotFoundException(message="User not found", details={"user_id": str(user_id)})

    return user


async def require_admin(current_user=Depends(get_current_user)):
    if not PermissionService.is_admin(current_user.role):
        logger.warning(
            "Permission denied",
            extra={"user_id": str(current_user.id), "resource": "admin", "action": "access"},
        )
        raise InsufficientPermissionsException(
            message="Admin access required", details={"user_id": str(current_user.id)}
        )
    return current_user


async def verify_service_key(x_service_key: str = Header(..., alias="X-Service-Key")):
    expected_key = settings.internal_service_key
    if not expected_key:
        raise InternalServerException(message="Internal service key not configured")
    if x_service_key != expected_key:
        logger.warning(
            "Permission denied",
            extra={"user_id": "internal-service", "resource": "service-key", "action": "verify"},
        )
        raise InsufficientPermissionsException(message="Invalid service key")
    return True
