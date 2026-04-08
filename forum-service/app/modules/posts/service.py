
"""Post business logic for forum-service.

This service owns post creation, enrichment, update, and deletion. It also
coordinates mentions, audit logging, and permission checks so the routers stay
thin.
"""

import re

import httpx
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.events import notify_user
from app.core.http_client import HttpClientSingleton
from app.core.logger import get_logger
from app.modules.comments.repository import CommentRepository
from app.modules.comments.query_filters import not_deleted_comments
from app.modules.posts.exceptions import PostNotFoundException, UnauthorizedModificationException
from app.modules.posts.models import Post
from app.modules.posts.repository import PostRepository
from app.modules.posts.schemas import PostCreate, PostUpdate
from app.modules.votes.models import Vote
from app.modules.votes.repository import VoteRepository
from app.shared.audit_service import log_audit_event
from app.shared.content_sanitizer import sanitize_user_content
from app.shared.permission_service import PermissionService

logger = get_logger()


class PostService:
    """Handle post creation, listing, enrichment, updates, and deletion.

The class wraps the repository layer and fills in the extra data that the API
needs, including vote counts, tag lists, comment previews, and upvoter data.
"""

    def __init__(self, repository: PostRepository, permission_service: PermissionService):
        """Store the repository and permission service used by post flows.

    The service keeps its own vote and comment repositories for batch enrichment,
    but the main post persistence still runs through the injected repository.
    """
        self.repository = repository
        self.permission_service = permission_service
        self.vote_repository = VoteRepository()
        self.comment_repository = CommentRepository()

    async def create_post(self, payload: PostCreate, user_id: int, user_name: str, db: AsyncSession) -> Post:
        """Create a post, sanitize content, and emit mention notifications.

    The method strips unsafe markup before saving and then scans the final text
    for mentions so notification fan-out uses the stored content.
    """
        sanitized_content = sanitize_user_content(payload.content)
        post = await self.repository.create(
            title=payload.title,
            content=sanitized_content,
            author_id=user_id,
            author_name=user_name,
            tags=payload.tags,
            db=db,
        )
        await self._notify_mentions(
            post_id=post.id,
            thread_id=post.thread_id,
            actor_id=user_id,
            actor_name=user_name,
            content=sanitized_content,
        )
        return post

    async def _notify_mentions(
        self,
        *,
        post_id: int,
        thread_id: str,
        actor_id: int,
        actor_name: str,
        content: str,
        comment_id: int | None = None,
    ) -> None:
        """Look for @mentions and publish notifications for matched users.

    The method resolves usernames through auth-service and skips the actor so a
    user never gets a self-mention notification.
    """
        mentions = {m.group(1) for m in re.finditer(r"@([A-Za-z0-9_]{1,100})", content or "")}
        if not mentions:
            return

        client = HttpClientSingleton.get_client()
        for username in mentions:
            try:
                resp = await client.get('/auth/internal/users/lookup', params={'username': username})
            except httpx.HTTPError:
                continue
            if resp.status_code != 200:
                continue
            data = resp.json() or {}
            target_user_id = data.get('id')
            if not target_user_id or int(target_user_id) == int(actor_id):
                continue
            await notify_user(
                user_id=int(target_user_id),
                kind='mention',
                message=f"{actor_name} mentioned you",
                actor_id=actor_id,
                actor_name=actor_name,
                post_id=post_id,
                comment_id=comment_id,
                thread_id=thread_id,
            )

    async def list_posts(
        self,
        page: int,
        per_page: int,
        sort: str,
        db: AsyncSession,
        include_deleted: bool = False,
    ) -> tuple[list[dict], int]:
        """Return paginated posts with enrichment data.

    The repository handles filtering and pagination; this method adds the derived
    counts and summary fields needed by the frontend.
    """
        posts, total = await self.repository.get_all(
            page=page,
            per_page=per_page,
            sort=sort,
            db=db,
            include_deleted_items=include_deleted,
        )
        # Batch enrich all posts at once instead of one-by-one
        items = await self._enrich_posts_batch(posts, db)
        return items, total

    async def list_posts_by_username(
        self,
        username: str,
        page: int,
        per_page: int,
        db: AsyncSession,
        include_deleted: bool = False,
    ) -> tuple[list[dict], int]:
        """Return paginated posts authored by a specific username.

    This is the profile-view variant of the main list endpoint, so it keeps the
    same enrichment shape and sorting behavior.
    """
        posts, total = await self.repository.get_by_username(
            username=username,
            page=page,
            per_page=per_page,
            db=db,
            include_deleted_items=include_deleted,
        )
        # Batch enrich all posts at once instead of one-by-one
        items = await self._enrich_posts_batch(posts, db)
        return items, total

    async def get_post(self, post_id: int, db: AsyncSession) -> Post:
        """Return a post by ID or raise a not-found error.

    The method centralizes the not-found handling so callers can use one helper
    instead of repeating repository checks everywhere.
    """
        post = await self.repository.get_by_id(post_id, db)
        if not post:
            raise PostNotFoundException(message='Post not found', details={'post_id': str(post_id)})
        return post

    async def get_post_by_ref(self, post_ref: str, db: AsyncSession) -> Post:
        """Return a post by numeric ID or thread ID.

    It first tries the integer primary key path and falls back to the thread ID
    lookup used by public URLs.
    """
        post = await self.repository.get_by_ref(post_ref, db)
        if not post:
            raise PostNotFoundException(message='Post not found', details={'post_ref': post_ref})
        return post

    async def _enrich_posts_batch(self, posts: list[Post], db: AsyncSession) -> list[dict]:
        """Attach vote, tag, comment, and upvoter data to a batch of posts.

    This is the main enrichment pass. It batches every expensive lookup so the
    API avoids per-row query chatter.
    """
        if not posts:
            return []

        post_ids = [post.id for post in posts]

        # Fetch all votes counts in one query
        vote_counts = await self._get_vote_counts_batch(post_ids, db)

        # Fetch all comments in one query
        comments_map = await self._get_comments_batch(post_ids, db)

        # Fetch all tags in one query
        tags_map = await self._get_tags_batch(post_ids, db)

        # Fetch all upvoters in one query + single batch API call
        upvoters_map = await self._get_upvoters_batch(post_ids, db)

        # Build enriched posts
        items = []
        for post in posts:
            items.append({
                'id': post.id,
                'thread_id': post.thread_id,
                'title': post.title,
                'content': post.content,
                'author_id': post.author_id,
                'author_name': post.author_name,
                'vote_count': vote_counts.get(post.id, 0),
                'comment_count': len(comments_map.get(post.id, [])),
                'tags': tags_map.get(post.id, []),
                'upvoters': upvoters_map.get(post.id, []),
                'is_deleted': post.is_deleted,
                'created_at': post.created_at,
                'updated_at': post.updated_at,
            })

        return items

    async def _get_vote_counts_batch(self, post_ids: list[int], db: AsyncSession) -> dict[int, int]:
        """Return vote totals for a batch of post IDs.

    The query collapses all post vote rows into one grouped result set so the
    service can render totals without extra round trips.
    """
        result = await db.execute(
            select(
                Vote.target_id,
                func.coalesce(func.sum(Vote.value), 0).label('vote_count')
            )
            .where(Vote.target_type == 'post')
            .where(Vote.target_id.in_(post_ids))
            .group_by(Vote.target_id)
        )
        return {row[0]: int(row[1]) for row in result.all()}

    async def _get_comments_batch(self, post_ids: list[int], db: AsyncSession) -> dict[int, list]:
        """Return non-deleted comments grouped by post ID.

    Only active comments are included here because deleted rows should not affect
    the normal post preview counts.
    """
        from app.modules.comments.models import Comment
        
        result = await db.execute(
            not_deleted_comments(select(Comment)).where(Comment.post_id.in_(post_ids))
            .order_by(Comment.created_at.asc())
        )
        comments = result.scalars().all()
        
        comments_map = {post_id: [] for post_id in post_ids}
        for comment in comments:
            comments_map[comment.post_id].append(comment)
        
        return comments_map

    async def _get_tags_batch(self, post_ids: list[int], db: AsyncSession) -> dict[int, list[str]]:
        """Return tags grouped by post ID.

    The repository already knows how to build this mapping, so the service simply
    passes the batch through unchanged.
    """
        return await self.repository.get_tags_for_posts(post_ids, db)

    async def _get_upvoters_batch(self, post_ids: list[int], db: AsyncSession) -> dict[int, list[dict]]:
        """Return a small upvoter summary for each post in the batch.

    The method limits the number of returned upvoters and falls back to empty
    lists when the auth-service lookup fails.
    """
        # Get upvoter IDs for all posts in one query
        result = await db.execute(
            select(Vote.target_id, Vote.user_id)
            .where(Vote.target_type == 'post')
            .where(Vote.target_id.in_(post_ids))
            .where(Vote.value == 1)
            .order_by(Vote.created_at.desc())
        )
        
        upvoters_map = {post_id: [] for post_id in post_ids}
        all_user_ids = set()
        upvoters_by_post = {}
        
        for target_id, user_id in result.all():
            if target_id not in upvoters_by_post:
                upvoters_by_post[target_id] = []
            upvoters_by_post[target_id].append(user_id)
            all_user_ids.add(user_id)
        
        if not all_user_ids:
            return upvoters_map
        
        # Batch fetch user details in single HTTP call
        client = HttpClientSingleton.get_client()
        ids_str = ','.join(str(uid) for uid in all_user_ids)
        
        try:
            response = await client.get(f'/auth/users/public-batch?ids={ids_str}')
            response.raise_for_status()
            users = response.json()
            users_by_id = {u['id']: u for u in users}
            
            # Map users back to posts
            for post_id, user_ids in upvoters_by_post.items():
                upvoters_map[post_id] = [
                    {'id': u['id'], 'username': u['username']}
                    for u in [users_by_id.get(uid) for uid in user_ids[:10]]  # Limit to 10 upvoters
                    if u is not None
                ]
        except Exception:
            # If auth service is down, return empty lists
            pass
        
        return upvoters_map

    async def enrich_post(self, post: Post, db: AsyncSession) -> dict:
        """Return the enriched representation for a single post.

    This is a convenience wrapper around the batch enricher so callers get the
    same payload shape even when they only fetched one row.
    """
        items = await self._enrich_posts_batch([post], db)
        return items[0] if items else {}

    async def _get_upvoters(self, post_id: int, db: AsyncSession) -> list[dict]:
        """Return upvoter summaries for a single post.

    It delegates to the batch implementation to keep the query path consistent
    with the list-view enrichment logic.
    """
        upvoters_map = await self._get_upvoters_batch([post_id], db)
        return upvoters_map.get(post_id, [])

    async def update_post(
        self,
        post_id: int,
        payload: PostUpdate,
        user_id: int,
        role: str,
        db: AsyncSession,
    ) -> Post:
        post = await self.get_post(post_id, db)
        if not self.permission_service.can_modify(post.author_id, user_id, role):
            logger.warning(
                'Permission denied',
                extra={'user_id': str(user_id), 'resource': f'post:{post_id}', 'action': 'update'},
            )
            raise UnauthorizedModificationException(
                message='You cannot edit this post',
                details={'post_id': str(post_id), 'user_id': str(user_id)},
            )

        data = payload.model_dump(exclude_none=True)
        if 'content' in data and data['content'] is not None:
            data['content'] = sanitize_user_content(data['content'])

        updated = await self.repository.update(post_id, data, db)
        updated_thread_id = getattr(updated, 'thread_id', None)
        updated_author_name = getattr(updated, 'author_name', None)
        if 'content' in data and data['content'] and updated_thread_id and updated_author_name:
            await self._notify_mentions(
                post_id=updated.id,
                thread_id=updated_thread_id,
                actor_id=user_id,
                actor_name=updated_author_name,
                content=data['content'],
            )
        await log_audit_event(
            db,
            user_id=user_id,
            action='post_updated',
            resource_type='post',
            resource_id=updated.id,
            details={'fields': list(data.keys())},
        )
        return updated

    async def delete_post(self, post_id: int, user_id: int, role: str, db: AsyncSession):
        post = await self.get_post(post_id, db)
        if not self.permission_service.can_modify(post.author_id, user_id, role):
            logger.warning(
                'Permission denied',
                extra={'user_id': str(user_id), 'resource': f'post:{post_id}', 'action': 'delete'},
            )
            raise UnauthorizedModificationException(
                message='You cannot delete this post',
                details={'post_id': str(post_id), 'user_id': str(user_id)},
            )

        await self.repository.soft_delete(post_id, db)
        logger.info(
            'Soft delete action',
            extra={'actor_id': str(user_id), 'target_id': str(post_id), 'resource_type': 'post'},
        )
        await log_audit_event(
            db,
            user_id=user_id,
            action='post_deleted',
            resource_type='post',
            resource_id=post_id,
            details={'role': role},
        )

    async def get_tags(self, post_id: int, db: AsyncSession) -> list[str]:
        return await self.repository.get_tags_for_post(post_id, db)
