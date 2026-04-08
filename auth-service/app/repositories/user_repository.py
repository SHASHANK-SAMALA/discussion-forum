
"""User persistence helpers for auth-service.

This repository encapsulates the SQLAlchemy access patterns for user accounts.
It handles soft-delete filtering, pagination, lookup helpers, and role updates.
"""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import UserNotFoundException, ValidationException
from app.models.user import User
from app.repositories.interfaces import AbstractUserRepository


def _not_deleted(statement):
    """Apply the soft-delete filter to a SQLAlchemy statement.

The helper keeps the deleted-row predicate in one place so every lookup can
reuse the same visibility rule without repeating the filter.
"""
    return statement.where(User.is_deleted.is_(False))


class UserRepository(AbstractUserRepository):
    """Read and write user records through SQLAlchemy.

The implementation keeps all user persistence behavior in one place so the
service layer can work with a small and predictable API.
"""

    def __init__(self, db: AsyncSession):
        """Store the active database session for repository operations.

    The repository only needs the current async session and never opens its own
    connection.
    """
        self.db = db

    async def create_user(self, email: str, username: str, hashed_password: str) -> User:
        """Insert a new user and return the persisted row.

    The newly created row is refreshed before return so callers receive the
    generated primary key and default column values immediately.
    """
        user = User(email=email, username=username, hashed_password=hashed_password)
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def get_by_email(self, email: str) -> User | None:
        """Return a non-deleted user matching the given email address.

    The soft-delete filter keeps account lookups from exposing rows that have been
    retired by the user or an admin.
    """
        result = await self.db.execute(_not_deleted(select(User).where(User.email == email)))
        return result.scalar_one_or_none()

    async def get_by_id(self, user_id: int) -> User | None:
        """Return a non-deleted user by numeric ID.

    This helper backs internal lookups where the caller already knows the user ID
    and just needs the active row, if one still exists.
    """
        result = await self.db.execute(_not_deleted(select(User).where(User.id == user_id)))
        return result.scalar_one_or_none()

    async def get_by_username(self, username: str) -> User | None:
        """Return a non-deleted user matching the given username.

    Username lookups are also filtered so deleted accounts stay hidden from the
    public profile and suggestion endpoints.
    """
        result = await self.db.execute(_not_deleted(select(User).where(User.username == username)))
        return result.scalar_one_or_none()

    async def update_user_role(self, user_id: int, role: str) -> User:
        """Change a user's role after validating the requested value.

    The repository validates the role name before touching the row so callers get
    an explicit error instead of persisting an invalid value.
    """
        if role not in {"admin", "moderator", "member"}:
            raise ValidationException(message="Invalid role", details={"role": role})

        user = await self.get_by_id(user_id)
        if not user:
            raise UserNotFoundException(message="User not found", details={"user_id": str(user_id)})

        user.role = role
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def list_by_username_prefix(self, query: str, limit: int = 10) -> list[User]:
        """Return users whose usernames start with the supplied prefix.

    This powers autocomplete-style lookups, so the result set stays short and
    sorted for easy display in the UI.
    """
        q = (query or "").strip()
        stmt = _not_deleted(select(User)).order_by(User.username.asc()).limit(limit)
        if q:
            stmt = stmt.where(User.username.ilike(f"{q}%"))
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def list_users(
        self,
        page: int = 1,
        per_page: int = 20,
        q: str = "",
        include_deleted_users: bool = False,
    ) -> tuple[list[User], int]:
        """Return a paginated user list and matching total count.

    The method builds both the page query and the count query from the same base
    filters so pagination metadata stays accurate.
    """
        offset = (page - 1) * per_page
        query = (q or "").strip()

        if include_deleted_users:
            base_stmt = select(User)
            count_stmt = select(func.count(User.id))
        else:
            base_stmt = _not_deleted(select(User))
            count_stmt = _not_deleted(select(func.count(User.id)))
        if query:
            pattern = f"%{query}%"
            base_stmt = base_stmt.where(User.username.ilike(pattern) | User.email.ilike(pattern))
            count_stmt = count_stmt.where(User.username.ilike(pattern) | User.email.ilike(pattern))

        rows_stmt = base_stmt.order_by(User.id.desc()).offset(offset).limit(per_page)
        rows = await self.db.execute(rows_stmt)
        users = list(rows.scalars().all())

        count_rows = await self.db.execute(count_stmt)
        total = int(count_rows.scalar() or 0)
        return users, total

    async def get_by_ids(self, ids: list[int]) -> list[User]:
        """Return all non-deleted users whose IDs are in the supplied list.

    Batch lookups keep internal service calls efficient when another service only
    needs public profile data for a small set of IDs.
    """
        if not ids:
            return []
        result = await self.db.execute(self.get_by_ids_statement(ids))
        return list(result.scalars().all())

    def get_by_ids_statement(self, ids: list[int]):
        """Build the SQL statement used for batch user lookups.

    Keeping the statement construction in one helper lets both single-user and
    batch call paths share the same soft-delete rule.
    """
        return _not_deleted(select(User).where(User.id.in_(ids)))
