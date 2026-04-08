
"""Helpers for building signed auth tokens.

The factory is a thin wrapper around the JWT helpers so the service layer can
construct tokens without importing security details directly.
"""

from app.core.security import create_access_token, create_refresh_token


class TokenFactory:
    """Small wrapper around token creation helpers.

The class keeps token construction in one place even though the work is just a
delegation to the security module.
"""

    @staticmethod
    def build_access_token(user_id: int, role: str, username: str | None = None) -> str:
        """Create a signed access token for the given user.

    Access tokens are the short-lived credential used on authenticated requests.
    """
        return create_access_token(user_id=user_id, role=role, username=username)

    @staticmethod
    def build_refresh_token(user_id: int, role: str, username: str | None = None) -> str:
        """Create a signed refresh token for the given user.

    Refresh tokens live longer and are stored so the server can revoke them.
    """
        return create_refresh_token(user_id=user_id, role=role, username=username)
