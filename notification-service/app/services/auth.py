
"""Helpers for extracting notification user identity from JWTs."""

from fastapi.security.utils import get_authorization_scheme_param
from jose import JWTError, jwt

from app.config import settings


def get_user_id_from_token(token: str | None) -> int | None:
    if not token:
        return None

    scheme, raw = get_authorization_scheme_param(
        token if token.lower().startswith("bearer ") else f"Bearer {token}"
    )
    if scheme.lower() != "bearer" or not raw:
        return None

    try:
        payload = jwt.decode(raw, settings.JWT_SECRET, algorithms=["HS256"])
        user_id = payload.get("user_id") or payload.get("sub")
        return int(user_id) if user_id is not None else None
    except (JWTError, ValueError, TypeError):
        return None

