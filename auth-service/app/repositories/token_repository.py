
"""Refresh token persistence helpers for auth-service.

This repository owns the refresh-token side of auth-service persistence. It
stores issued tokens, resolves them during refresh, and deletes them on logout.
"""

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.refresh_token import RefreshToken
from app.repositories.interfaces import AbstractTokenRepository


class TokenRepository(AbstractTokenRepository):
    """Store and remove refresh tokens in the database.

The implementation is intentionally small because refresh tokens are only
created, looked up, and revoked.
"""

    def __init__(self, db: AsyncSession):
        """Store the active database session for token operations.

    The repository works entirely through the session that is injected by the
    request handler or service layer.
    """
        self.db = db

    async def save_refresh_token(self, user_id: int, token: str) -> RefreshToken:
        """Persist a newly issued refresh token.

    The token is committed immediately so later refresh and logout requests can
    verify it against the database.
    """
        refresh_token = RefreshToken(user_id=user_id, token=token)
        self.db.add(refresh_token)
        await self.db.commit()
        await self.db.refresh(refresh_token)
        return refresh_token

    async def get_by_token(self, token: str) -> RefreshToken | None:
        """Return the refresh-token row for a specific token string.

    This lookup powers the refresh flow, which needs to confirm that the token is
    still present before issuing a new access token.
    """
        result = await self.db.execute(select(RefreshToken).where(RefreshToken.token == token))
        return result.scalar_one_or_none()

    async def delete_by_token(self, token: str) -> None:
        """Remove a refresh token from the database.

    Deleting the row is what makes server-side logout effective after the cookie
    has been cleared on the client.
    """
        await self.db.execute(delete(RefreshToken).where(RefreshToken.token == token))
        await self.db.commit()
