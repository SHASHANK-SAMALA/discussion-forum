
"""Post persistence helpers for forum-service.

This repository owns the SQLAlchemy access patterns for posts, tags, and
derived ranking queries.
"""

from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.posts.query_filters import not_deleted_posts
from app.modules.comments.models import Comment
from app.modules.posts.models import Post, PostTag
from app.modules.search.models import Tag
from app.modules.votes.models import Vote


class PostRepository:
    """Read and write post records through SQLAlchemy.

The repository keeps the storage layer focused on persistence, sorting, and
tag association management.
"""

    async def create(
        self,
        title: str,
        content: str,
        author_id: int,
        author_name: str,
        tags: list[str],
        db: AsyncSession,
    ) -> Post:
        """Insert a new post and attach any requested tags.

    The new row is flushed before tag creation so the relationship rows can point
    at the generated post ID.
    """
        post = Post(title=title, content=content, author_id=author_id, author_name=author_name)
        db.add(post)
        await db.flush()

        for tag_name in tags:
            tag_name = tag_name.strip().lower()
            if not tag_name:
                continue

            result = await db.execute(select(Tag).where(Tag.name == tag_name))
            tag = result.scalar_one_or_none()
            if not tag:
                tag = Tag(name=tag_name)
                db.add(tag)
                await db.flush()

            db.add(PostTag(post_id=post.id, tag_id=tag.id))

        await db.commit()
        await db.refresh(post)
        return post

    async def get_by_id(self, post_id: int, db: AsyncSession) -> Post | None:
        """Return a non-deleted post by numeric ID."""
        result = await db.execute(not_deleted_posts(select(Post).where(Post.id == post_id)))
        return result.scalar_one_or_none()

    async def get_by_thread_id(self, thread_id: str, db: AsyncSession) -> Post | None:
        """Return a non-deleted post by thread identifier."""
        result = await db.execute(not_deleted_posts(select(Post).where(Post.thread_id == thread_id)))
        return result.scalar_one_or_none()

    async def get_by_ref(self, post_ref: str, db: AsyncSession) -> Post | None:
        """Resolve either a numeric ID or a thread ID into one post row."""
        if not post_ref:
            return None
        if post_ref.isdigit():
            return await self.get_by_id(int(post_ref), db)
        return await self.get_by_thread_id(post_ref, db)

    async def get_all(
        self,
        page: int,
        per_page: int,
        sort: str,
        db: AsyncSession,
        include_deleted_items: bool = False,
    ) -> tuple[list[Post], int]:
        """Return paginated posts and the matching total count.

    The query supports several ranking modes so the API can reuse one repository
    method for latest, top, popular, and trending views.
    """
        offset = (page - 1) * per_page

        vote_sum_subq = (
            select(Vote.target_id.label('post_id'), func.coalesce(func.sum(Vote.value), 0).label('vote_sum'))
            .where(Vote.target_type == 'post')
            .group_by(Vote.target_id)
            .subquery()
        )
        comment_count_subq = (
            select(Comment.post_id.label('post_id'), func.count(Comment.id).label('comment_count'))
            .where(Comment.is_deleted.is_(False))
            .group_by(Comment.post_id)
            .subquery()
        )
        recent_vote_sum_subq = (
            select(Vote.target_id.label('post_id'), func.coalesce(func.sum(Vote.value), 0).label('recent_vote_sum'))
            .where(Vote.target_type == 'post')
            .where(Vote.created_at >= (func.now() - text("interval '24 hours'")))
            .group_by(Vote.target_id)
            .subquery()
        )
        recent_comment_count_subq = (
            select(Comment.post_id.label('post_id'), func.count(Comment.id).label('recent_comment_count'))
            .where(Comment.is_deleted.is_(False))
            .where(Comment.created_at >= (func.now() - text("interval '24 hours'")))
            .group_by(Comment.post_id)
            .subquery()
        )

        vote_sum_col = func.coalesce(vote_sum_subq.c.vote_sum, 0)
        comment_count_col = func.coalesce(comment_count_subq.c.comment_count, 0)
        recent_vote_sum_col = func.coalesce(recent_vote_sum_subq.c.recent_vote_sum, 0)
        recent_comment_count_col = func.coalesce(recent_comment_count_subq.c.recent_comment_count, 0)

        if sort == 'top':
            order_clause = (vote_sum_col.desc(), Post.created_at.desc())
        elif sort == 'popular':
            # "Hot" = total engagement with mild time decay.
            hot_score = (vote_sum_col * 3 + comment_count_col * 2) / func.power(
                func.greatest(func.extract('epoch', func.now() - Post.created_at) / 3600.0, 1.0) + 2.0,
                0.35,
            )
            order_clause = (hot_score.desc(), vote_sum_col.desc(), Post.created_at.desc())
        elif sort == 'trending':
            # "Rising" = recent momentum from last 24h.
            rising_score = recent_vote_sum_col * 4 + recent_comment_count_col * 3
            order_clause = (rising_score.desc(), recent_vote_sum_col.desc(), Post.created_at.desc())
        else:
            order_clause = (Post.created_at.desc(),)

        stmt = (
            select(Post)
            .outerjoin(vote_sum_subq, vote_sum_subq.c.post_id == Post.id)
            .outerjoin(comment_count_subq, comment_count_subq.c.post_id == Post.id)
            .outerjoin(recent_vote_sum_subq, recent_vote_sum_subq.c.post_id == Post.id)
            .outerjoin(recent_comment_count_subq, recent_comment_count_subq.c.post_id == Post.id)
            .order_by(*order_clause)
            .offset(offset)
            .limit(per_page)
        )

        if not include_deleted_items:
            stmt = not_deleted_posts(stmt)
        result = await db.execute(stmt)
        posts = result.scalars().all()

        count_stmt = select(func.count(Post.id))
        if not include_deleted_items:
            count_stmt = not_deleted_posts(count_stmt)
        count_result = await db.execute(count_stmt)
        total = count_result.scalar() or 0

        return list(posts), int(total)

    async def get_by_username(
        self,
        username: str,
        page: int,
        per_page: int,
        db: AsyncSession,
        include_deleted_items: bool = False,
    ) -> tuple[list[Post], int]:
        """Return paginated posts for one author and the total count."""
        offset = (page - 1) * per_page

        stmt = (
            select(Post)
            .where(Post.author_name == username)
            .order_by(Post.created_at.desc())
            .offset(offset)
            .limit(per_page)
        )
        if not include_deleted_items:
            stmt = not_deleted_posts(stmt)
        result = await db.execute(stmt)
        posts = result.scalars().all()

        count_stmt = select(func.count(Post.id)).where(Post.author_name == username)
        if not include_deleted_items:
            count_stmt = not_deleted_posts(count_stmt)
        count_result = await db.execute(count_stmt)
        total = count_result.scalar() or 0

        return list(posts), int(total)

    async def update(self, post_id: int, data: dict, db: AsyncSession) -> Post:
        """Apply partial post updates and return the refreshed row."""
        post = await self.get_by_id(post_id, db)
        for key, value in data.items():
            if value is not None:
                setattr(post, key, value)

        await db.commit()
        await db.refresh(post)
        return post

    async def soft_delete(self, post_id: int, db: AsyncSession):
        """Mark a post as deleted without removing the row."""
        post = await db.scalar(select(Post).where(Post.id == post_id))
        if post is None:
            return
        post.soft_delete()
        await db.commit()

    async def get_tags_for_post(self, post_id: int, db: AsyncSession) -> list[str]:
        """Return the tag names attached to one post."""
        result = await db.execute(
            select(Tag.name).join(PostTag, PostTag.tag_id == Tag.id).where(PostTag.post_id == post_id)
        )
        return list(result.scalars().all())

    async def get_tags_for_posts(self, post_ids: list[int], db: AsyncSession) -> dict[int, list[str]]:
        """Return tags grouped by post ID for a batch of posts."""
        if not post_ids:
            return {}

        result = await db.execute(
            select(PostTag.post_id, Tag.name)
            .join(Tag, Tag.id == PostTag.tag_id)
            .where(PostTag.post_id.in_(post_ids))
            .order_by(PostTag.post_id.asc(), Tag.name.asc())
        )

        tags_map: dict[int, list[str]] = {post_id: [] for post_id in post_ids}
        for post_id, tag_name in result.all():
            tags_map.setdefault(post_id, []).append(tag_name)
        return tags_map
