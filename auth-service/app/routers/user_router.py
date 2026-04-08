
"""Authenticated user profile and lookup endpoints."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_user, get_db, verify_service_key
from app.core.exceptions import (
    InsufficientPermissionsException,
    UserNotFoundException,
    ValidationException,
)
from app.core.logger import get_logger
from app.core.security import verify_password
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserDeleteRequest, UserResponse, UserSuggestion, UserUpdate

router = APIRouter(prefix="/auth", tags=["users"])
logger = get_logger()


@router.get("/me", response_model=UserResponse)
async def get_me(current_user=Depends(get_current_user)):
    """Return the currently authenticated user."""
    return current_user


@router.patch("/me", response_model=UserResponse)
async def update_me(payload: UserUpdate, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    """Update editable fields on the current user's profile."""
    data = payload.model_dump(exclude_none=True)
    if data:
        for key, value in data.items():
            setattr(current_user, key, value)
        db.add(current_user)
        await db.commit()
        await db.refresh(current_user)
    return current_user


@router.get("/users/lookup", response_model=UserResponse)
async def lookup_user_by_username(
    username: str = Query(..., min_length=1, max_length=100),
    db: AsyncSession = Depends(get_db),
):
    """Look up a public user record by username."""
    repo = UserRepository(db)
    user = await repo.get_by_username(username)
    if not user:
        raise UserNotFoundException(message="User not found", details={"username": username})
    return user


@router.get("/internal/users/lookup", response_model=UserResponse)
async def lookup_user_by_username_internal(
    username: str = Query(..., min_length=1, max_length=100),
    db: AsyncSession = Depends(get_db),
    _service_verified: bool = Depends(verify_service_key),
):
    """Look up a user by username for trusted service-to-service calls."""
    repo = UserRepository(db)
    user = await repo.get_by_username(username)
    if not user:
        raise UserNotFoundException(message="User not found", details={"username": username})
    return user


@router.get("/users/by-id/{user_id}", response_model=UserResponse)
async def get_user_by_id(
    user_id: int, db: AsyncSession = Depends(get_db), service_verified: bool = Depends(verify_service_key)
):
    """Fetch a user by numeric ID for internal service calls."""
    repo = UserRepository(db)
    user = await repo.get_by_id(user_id)
    if not user:
        raise UserNotFoundException(message="User not found", details={"user_id": str(user_id)})
    return user


@router.get("/users/suggest", response_model=list[UserSuggestion])
async def suggest_users(
    q: str = Query("", min_length=0, max_length=100),
    limit: int = Query(8, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """Return username suggestions for autocomplete-style lookups."""
    repo = UserRepository(db)
    return await repo.list_by_username_prefix(q, limit)


@router.get("/users/public-batch", response_model=list[UserSuggestion])
async def get_public_users_batch(
    ids: str = Query(..., description="Comma separated list of user IDs"),
    db: AsyncSession = Depends(get_db),
):
    """Return a public subset of users for a comma-separated list of IDs."""
    try:
        user_ids = [int(i.strip()) for i in ids.split(",") if i.strip().isdigit()]
    except ValueError:
        user_ids = []
    if not user_ids:
        return []

    repo = UserRepository(db)
    return await repo.get_by_ids(user_ids)


@router.delete("/me")
async def delete_me(
    payload: UserDeleteRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Soft-delete the current user's account after password confirmation."""
    if not verify_password(payload.password, current_user.hashed_password):
        raise ValidationException(message="Password is incorrect")

    current_user.soft_delete()
    db.add(current_user)
    await db.commit()
    logger.info(
        "Soft delete action",
        extra={"actor_id": str(current_user.id), "target_id": str(current_user.id), "resource_type": "user"},
    )
    return {"ok": True}


@router.get("/users/batch", response_model=list[UserResponse])
async def get_users_batch(
    ids: str = Query(..., description="Comma separated list of user IDs"),
    db: AsyncSession = Depends(get_db),
    service_verified: bool = Depends(verify_service_key),
):
    """Return full user records for trusted service-to-service batch lookups."""
    if not service_verified:
        raise InsufficientPermissionsException(message="Service verification failed")

    try:
        user_ids = [int(i.strip()) for i in ids.split(",") if i.strip().isdigit()]
    except ValueError:
        user_ids = []
    if not user_ids:
        return []
    repo = UserRepository(db)
    return await repo.get_by_ids(user_ids)
