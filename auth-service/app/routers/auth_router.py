
"""Public authentication endpoints.

This router owns registration, login, refresh, logout, and password-change
flows. It keeps the HTTP surface small and delegates account rules to the auth
service.
"""

from fastapi import APIRouter, Cookie, Depends, Request, Response, status
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, get_db
from app.core.exceptions import TokenInvalidException
from app.repositories.token_repository import TokenRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import ChangePasswordRequest, LoginRequest, TokenResponse
from app.schemas.user import UserCreate, UserResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])

# Create limiter instance for this router
limiter = Limiter(key_func=get_remote_address)


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("5/minute")
async def register(request: Request, payload: UserCreate, db: AsyncSession = Depends(get_db)):
    """Register a new user account.

The service performs duplicate checks, persistence, and response shaping for
the newly created account.
"""
    service = AuthService(UserRepository(db), TokenRepository(db))
    return await service.register(payload)


@router.post("/login", response_model=TokenResponse)
@limiter.limit("5/minute")
async def login(request: Request, payload: LoginRequest, response: Response, db: AsyncSession = Depends(get_db)):
    """Authenticate a user and issue tokens.

The refresh token is stored in an HTTP-only cookie so the browser can renew
the access token without exposing the long-lived secret to JavaScript.
"""
    service = AuthService(UserRepository(db), TokenRepository(db))
    access_token, refresh_token = await service.login(payload.email, payload.password)

    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=60 * 60 * 24 * 7,
    )

    return TokenResponse(access_token=access_token)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(refresh_token: str | None = Cookie(default=None), db: AsyncSession = Depends(get_db)):
    """Exchange the refresh cookie for a new access token.

If the cookie is missing, the router raises a token error before hitting the
service layer.
"""
    if not refresh_token:
        raise TokenInvalidException(message="Missing refresh token")

    service = AuthService(UserRepository(db), TokenRepository(db))
    access_token = await service.refresh(refresh_token)
    return TokenResponse(access_token=access_token)


@router.post("/logout")
async def logout(
    response: Response,
    refresh_token: str | None = Cookie(default=None),
    db: AsyncSession = Depends(get_db),
):
    """Invalidate the refresh token and clear the cookie.

This removes the stored token from the database and clears the browser cookie
so the session cannot be reused.
"""
    service = AuthService(UserRepository(db), TokenRepository(db))
    await service.logout(refresh_token)
    response.delete_cookie("refresh_token")
    return {"message": "Logged out"}


@router.post("/change-password")
async def change_password(
    payload: ChangePasswordRequest,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Change the authenticated user's password.

The current password is verified first, then the service hashes and stores the
replacement value.
"""
    service = AuthService(UserRepository(db), TokenRepository(db))
    await service.change_password(int(current_user.id), payload.current_password, payload.new_password)
    return {"ok": True}
