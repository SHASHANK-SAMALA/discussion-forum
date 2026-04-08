
"""Administrative user management endpoints."""

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db, require_admin
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserResponse

router = APIRouter(prefix="/auth", tags=["admin"])


class RoleUpdateRequest(BaseModel):
    """Request body for changing a user's role."""

    role: str


@router.patch("/users/{user_id}/role", response_model=UserResponse)
async def update_user_role(
    user_id: int,
    payload: RoleUpdateRequest,
    db: AsyncSession = Depends(get_db),
    _admin=Depends(require_admin),
):
    """Update a user's role after admin authorization."""
    user_repo = UserRepository(db)
    user = await user_repo.update_user_role(user_id, payload.role)
    return user


@router.get("/users", response_model=dict)
async def list_users(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    q: str = Query("", min_length=0, max_length=120),
    include_deleted_users: bool = Query(False, alias="include_deleted"),
    db: AsyncSession = Depends(get_db),
    _admin=Depends(require_admin),
):
    """List users with pagination and optional deleted-user visibility."""
    user_repo = UserRepository(db)
    users, total = await user_repo.list_users(
        page=page,
        per_page=per_page,
        q=q,
        include_deleted_users=include_deleted_users,
    )
    return {
        "items": [UserResponse.model_validate(user).model_dump() for user in users],
        "total": total,
        "page": page,
        "per_page": per_page,
    }
