
"""Authentication and account management business logic.

This service owns registration, login, token rotation, logout, and password
change flows. It sits between the routers and the persistence layer so the
HTTP handlers stay small and the auth rules stay centralized.
"""

from app.core.exceptions import (
    InvalidCredentialsException,
    TokenInvalidException,
    UserAlreadyExistsException,
    UserNotFoundException,
    ValidationException,
)
from app.core.logger import get_logger
from app.core.security import decode_token, hash_password, verify_password
from app.repositories.token_repository import TokenRepository
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate
from app.services.token_factory import TokenFactory

logger = get_logger()


class AuthService:
    """Handle registration, login, token refresh, and password changes.

The class combines user persistence, refresh-token storage, and JWT helpers to
present one consistent account-management API to the routers.
"""

    def __init__(self, user_repo: UserRepository, token_repo: TokenRepository):
        """Store the repositories used by auth operations.

    Both repositories are required for the split between user accounts and
    refresh-token persistence.
    """
        self.user_repo = user_repo
        self.token_repo = token_repo

    async def register(self, payload: UserCreate):
        """Create a new user account if the email is not already registered.

    The service performs the duplicate-email check before hashing the password so
    the database only sees validated registration data.
    """
        existing = await self.user_repo.get_by_email(payload.email)
        if existing:
            raise UserAlreadyExistsException(
                message="Email already registered",
                details={"email": payload.email},
            )

        user = await self.user_repo.create_user(
            email=payload.email,
            username=payload.username,
            hashed_password=hash_password(payload.password),
        )
        logger.info("User registered", extra={"user_id": str(user.id), "email": user.email})
        return user

    async def login(self, email: str, password: str) -> tuple[str, str]:
        """Validate credentials and return a fresh access/refresh token pair.

    Successful logins always rotate both tokens together so the refresh token can
    be tracked and revoked independently from the short-lived access token.
    """
        user = await self.user_repo.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            logger.warning("Authentication failed", extra={"reason": "invalid_credentials", "email": email})
            raise InvalidCredentialsException(message="Invalid credentials", details={"email": email})

        access_token = TokenFactory.build_access_token(user_id=user.id, role=user.role, username=user.username)
        refresh_token = TokenFactory.build_refresh_token(user_id=user.id, role=user.role, username=user.username)
        await self.token_repo.save_refresh_token(user_id=user.id, token=refresh_token)
        logger.info("User login successful", extra={"user_id": str(user.id)})
        return access_token, refresh_token

    async def refresh(self, refresh_token: str) -> str:
        """Exchange a valid refresh token for a new access token.

    The token must still decode, match the stored refresh row, and belong to a
    known user before a replacement access token is issued.
    """
        payload = decode_token(refresh_token)
        if payload.get("type") != "refresh":
            logger.warning("Authentication failed", extra={"reason": "invalid_refresh_token_type"})
            raise TokenInvalidException(message="Invalid refresh token")

        token_in_db = await self.token_repo.get_by_token(refresh_token)
        if not token_in_db:
            logger.warning("Authentication failed", extra={"reason": "refresh_token_revoked"})
            raise TokenInvalidException(message="Refresh token revoked")

        user = await self.user_repo.get_by_id(int(payload["sub"]))
        if not user:
            logger.warning("Authentication failed", extra={"reason": "refresh_user_not_found"})
            raise UserNotFoundException(message="User not found")

        logger.info("Token refreshed", extra={"user_id": str(user.id)})
        return TokenFactory.build_access_token(user_id=user.id, role=user.role, username=user.username)

    async def logout(self, refresh_token: str | None) -> None:
        """Delete the stored refresh token so the session can no longer be reused.

    This is the server-side logout path. Removing the refresh token prevents the
    browser from silently renewing the session after the cookie is cleared.
    """
        if refresh_token:
            user_id = "unknown"
            try:
                payload = decode_token(refresh_token)
                user_id = str(payload.get("sub") or "unknown")
            except Exception:
                user_id = "unknown"
            await self.token_repo.delete_by_token(refresh_token)
            logger.info("User logout successful", extra={"user_id": user_id})

    async def change_password(self, user_id: int, current_password: str, new_password: str) -> None:
        """Update the user's password after verifying the current one.

    The method rechecks the existing password before replacing it so accidental
    or unauthorized password changes cannot bypass the current-secret check.
    """
        user = await self.user_repo.get_by_id(user_id)
        if not user or not verify_password(current_password, user.hashed_password):
            raise ValidationException(message="Current password is incorrect", details={"user_id": str(user_id)})
        user.hashed_password = hash_password(new_password)
        self.user_repo.db.add(user)  # type: ignore[attr-defined]
        await self.user_repo.db.commit()  # type: ignore[attr-defined]
