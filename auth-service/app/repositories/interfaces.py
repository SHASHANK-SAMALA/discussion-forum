
"""Repository interfaces used by auth-service."""

from abc import ABC, abstractmethod

from app.models.refresh_token import RefreshToken
from app.models.user import User


class AbstractUserRepository(ABC):
    """Define the user repository contract."""

    @abstractmethod
    async def create_user(self, email: str, username: str, hashed_password: str) -> User:
        """Create a user record and return it."""
        pass

    @abstractmethod
    async def get_by_email(self, email: str) -> User | None:
        """Return a user by email address."""
        pass

    @abstractmethod
    async def get_by_id(self, user_id: int) -> User | None:
        """Return a user by numeric ID."""
        pass


class AbstractTokenRepository(ABC):
    """Define the refresh-token repository contract."""

    @abstractmethod
    async def save_refresh_token(self, user_id: int, token: str) -> RefreshToken:
        """Persist a refresh token."""
        pass

    @abstractmethod
    async def get_by_token(self, token: str) -> RefreshToken | None:
        """Return a refresh token row for a token string."""
        pass

    @abstractmethod
    async def delete_by_token(self, token: str) -> None:
        """Delete a refresh token by token string."""
        pass
