
"""Read-only search queries for forum posts.

The repository keeps post search logic in one place so services and routers can
ask for search results without building SQL themselves.
"""

from datetime import date

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.posts.models import Post, PostTag
from app.modules.posts.query_filters import not_deleted_posts
from app.modules.search.models import Tag


class SearchRepository:
    """Read-only search helpers for forum posts.

    Each method accepts a db session directly rather than storing one as state.
    """

    async def search_by_keyword(self, query: str, db: AsyncSession) -> list[Post]:
        """Search posts by keyword using PostgreSQL full-text search.

        Falls back to the 50 most recent non-deleted posts if the query is blank.
        """
        if not (query or '').strip():
            result = await db.execute(not_deleted_posts(select(Post)).order_by(Post.created_at.desc()).limit(50))
            return list(result.scalars().all())
        ts_query = func.plainto_tsquery('english', query)
        search_vector = func.to_tsvector(
            'english',
            func.coalesce(Post.title, '') + ' ' + func.coalesce(Post.content, ''),
        )
        rank = func.ts_rank(search_vector, ts_query)
        result = await db.execute(
            not_deleted_posts(select(Post))
            .where(search_vector.op('@@')(ts_query))
            .order_by(rank.desc(), Post.created_at.desc())
            .limit(50)
        )
        return list(result.scalars().all())

    async def search_by_tag(self, tag_name: str, db: AsyncSession) -> list[Post]:
        """Return posts that match a given tag name.

        The tag is normalized to lowercase before searching.
        """
        result = await db.execute(
            not_deleted_posts(select(Post))
            .join(PostTag, PostTag.post_id == Post.id)
            .join(Tag, Tag.id == PostTag.tag_id)
            .where(Tag.name == tag_name.lower())
            .order_by(Post.created_at.desc())
        )
        return list(result.scalars().all())

    async def search_by_date(self, from_date: date | None, to_date: date | None, db: AsyncSession) -> list[Post]:
        """Return posts created within an optional date range.

        Either boundary can be omitted. If both boundaries are None, all
        non-deleted posts are returned.
        """
        query = not_deleted_posts(select(Post))
        if from_date:
            query = query.where(Post.created_at >= from_date)
        if to_date:
            query = query.where(Post.created_at <= to_date)

        result = await db.execute(query.order_by(Post.created_at.desc()))
        return list(result.scalars().all())
