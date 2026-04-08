
"""Comment persistence helpers for forum-service.

This repository handles the SQLAlchemy access patterns for comments, including
thread lookups, parent/child filtering, and soft deletion.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.comments.models import Comment
from app.modules.comments.query_filters import not_deleted_comments


class CommentRepository:
    """Read and write comment records through SQLAlchemy.

The repository keeps comment persistence separate from the business rules so
services can focus on reply handling and permission checks.
"""

    async def create(
        self,
        post_id: int,
        content: str,
        author_id: int,
        author_name: str,
        parent_id: int | None,
        db: AsyncSession,
    ) -> Comment:
        """Insert a new comment and return the persisted row.

The row is refreshed before return so the caller can use the generated ID and
timestamps immediately.
"""
        comment = Comment(
            post_id=post_id,
            content=content,
            author_id=author_id,
            author_name=author_name,
            parent_id=parent_id,
        )
        db.add(comment)
        await db.commit()
        await db.refresh(comment)
        return comment

    async def get_for_post(self, post_id: int, db: AsyncSession, include_deleted: bool = False) -> list[Comment]:
        """Return comments for one post, optionally including deleted rows.

The default path hides deleted comments so the normal feed only shows active
discussion.
"""
        stmt = select(Comment).where(Comment.post_id == post_id).order_by(Comment.created_at.asc())
        if not include_deleted:
            stmt = not_deleted_comments(stmt)
        result = await db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, comment_id: int, db: AsyncSession) -> Comment | None:
        """Return a non-deleted comment by numeric ID.

This is the standard lookup path used by the comment service before update
or delete operations.
"""
        result = await db.execute(not_deleted_comments(select(Comment).where(Comment.id == comment_id)))
        return result.scalar_one_or_none()

    async def update(self, comment_id: int, content: str, db: AsyncSession) -> Comment:
        """Update a comment's content and return the refreshed row.

The repository reuses the same lookup helper so the update path respects the
soft-delete visibility rule.
"""
        comment = await self.get_by_id(comment_id, db)
        comment.content = content
        await db.commit()
        await db.refresh(comment)
        return comment

    async def soft_delete(self, comment_id: int, db: AsyncSession):
        """Mark a comment as deleted and replace its visible content.

The original row is preserved so moderation tools and reply chains can still
reference it later.
"""
        comment = await db.scalar(select(Comment).where(Comment.id == comment_id))
        if comment is None:
            return
        comment.soft_delete()
        comment.content = '[deleted]'
        await db.commit()
