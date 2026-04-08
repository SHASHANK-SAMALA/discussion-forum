
"""Vote persistence helpers for forum-service."""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.votes.models import Vote


class VoteRepository:
    """Read and write vote records using SQLAlchemy."""

    async def get_user_vote(self, user_id: int, target_type: str, target_id: int, db: AsyncSession) -> Vote | None:
        """Return the most recent vote cast by a user for a target."""
        result = await db.execute(
            select(Vote)
            .where(Vote.user_id == user_id)
            .where(Vote.target_type == target_type)
            .where(Vote.target_id == target_id)
            .order_by(Vote.id.desc())
            .limit(1)
        )
        return result.scalars().first()

    async def cast(self, user_id: int, target_type: str, target_id: int, value: int, db: AsyncSession) -> str:
        """Create or update a vote and report what changed."""
        existing = await self.get_user_vote(user_id, target_type, target_id, db)
        if existing is None:
            db.add(Vote(user_id=user_id, target_type=target_type, target_id=target_id, value=value))
            await db.commit()
            return 'created'

        if existing.value == value:
            return 'unchanged'

        existing.value = value
        await db.commit()
        return 'updated'

    async def get_count(self, target_type: str, target_id: int, db: AsyncSession) -> int:
        """Return the total vote score for a target."""
        result = await db.execute(
            select(func.coalesce(func.sum(Vote.value), 0))
            .where(Vote.target_type == target_type)
            .where(Vote.target_id == target_id)
        )
        return int(result.scalar() or 0)

    async def get_upvoters(self, target_type: str, target_id: int, db: AsyncSession) -> list[int]:
        """Return user IDs for the most recent upvotes on a target."""
        result = await db.execute(
            select(Vote.user_id)
            .where(Vote.target_type == target_type)
            .where(Vote.target_id == target_id)
            .where(Vote.value == 1)
            .order_by(Vote.created_at.desc())
            .limit(100)
        )
        return list(result.scalars().all())
