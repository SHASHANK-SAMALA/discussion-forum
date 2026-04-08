
"""Comment business logic for forum-service.

This service owns comment creation, reply handling, moderation checks, and
response enrichment. It keeps the router thin while coordinating notifications,
audit logging, and avatar lookup work.
"""

import re

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.events import notify_user
from app.core.exceptions import AppException
from app.core.http_client import HttpClientSingleton
from app.core.logger import get_logger
from app.modules.comments.exceptions import CommentNotFoundException, UnauthorizedModificationException
from app.modules.comments.models import Comment
from app.modules.comments.repository import CommentRepository
from app.modules.comments.schemas import CommentCreate, CommentUpdate
from app.modules.posts.repository import PostRepository
from app.modules.votes.repository import VoteRepository
from app.shared.audit_service import log_audit_event
from app.shared.content_sanitizer import sanitize_user_content
from app.shared.permission_service import PermissionService

logger = get_logger()


class CommentService:
    """Handle comment creation, loading, update, and deletion flows.

The class coordinates the comment, post, vote, and permission repositories so
comment APIs can stay focused on request handling.
"""

    def __init__(
        self,
        comment_repository: CommentRepository,
        post_repository: PostRepository,
        permission_service: PermissionService,
    ):
        """Store repositories and permission helpers used by comment flows.

    The service keeps the repository instances it needs for parent lookup,
    permission checks, vote counts, and post ownership validation.
    """
        self.comment_repository = comment_repository
        self.post_repository = post_repository
        self.permission_service = permission_service
        self.vote_repository = VoteRepository()

    async def _fetch_avatar_url(self, user_id: int) -> str | None:
        """Look up the user's avatar URL from auth-service when available.

    The helper falls back to ``None`` if the auth-service call fails or returns
    an empty batch, which keeps comment enrichment resilient.
    """
        client = HttpClientSingleton.get_client()
        try:
            response = await client.get('/auth/users/public-batch', params={'ids': str(user_id)})
        except httpx.HTTPError:
            return None
        if response.status_code != 200:
            return None
        data = response.json() or []
        if not data:
            return None
        return data[0].get('avatar_url')

    async def add_comment(self, payload: CommentCreate, user_id: int, user_name: str, db: AsyncSession) -> Comment:
        """Create a comment, notify related users, and process mentions.

    The method validates the target post and parent comment, sanitizes the body,
    persists the row, and then fans out reply and mention notifications.
    """
        post = await self.post_repository.get_by_id(payload.post_id, db)
        if not post:
            raise AppException(
                message='Post not found',
                error_code='POST_NOT_FOUND',
                http_status=404,
                details={'post_id': str(payload.post_id)},
            )

        parent = None
        if payload.parent_id:
            parent = await self.comment_repository.get_by_id(payload.parent_id, db)
            if not parent or parent.post_id != payload.post_id:
                raise CommentNotFoundException(
                    message='Parent comment not found',
                    details={'parent_id': str(payload.parent_id), 'post_id': str(payload.post_id)},
                )

        sanitized_content = sanitize_user_content(payload.content)
        comment = await self.comment_repository.create(
            post_id=payload.post_id,
            content=sanitized_content,
            author_id=user_id,
            author_name=user_name,
            parent_id=payload.parent_id,
            db=db,
        )

        notified_user_ids: set[int] = set()

        async def _notify(target_user_id: int | None, kind: str, message: str) -> None:
            if not target_user_id:
                return
            target = int(target_user_id)
            if target == int(user_id) or target in notified_user_ids:
                return
            await notify_user(
                user_id=target,
                kind=kind,
                message=message,
                actor_id=user_id,
                actor_name=user_name,
                post_id=payload.post_id,
                comment_id=comment.id,
                thread_id=post.thread_id,
            )
            notified_user_ids.add(target)

        # Notify post author of reply
        await _notify(post.author_id, "post_reply", f"{user_name} commented on your post")

        # Notify parent comment author if this is a reply
        if parent:
            await _notify(parent.author_id, "comment_reply", f"{user_name} replied to your comment")

            # Notify all ancestors in thread
            ancestor = parent
            while ancestor and ancestor.parent_id:
                ancestor = await self.comment_repository.get_by_id(int(ancestor.parent_id), db)
                if not ancestor:
                    break
                await _notify(ancestor.author_id, "thread_reply", f"{user_name} replied in your comment thread")

        # Handle @mentions
        mentions = {m.group(1) for m in re.finditer(r"@([A-Za-z0-9_]{1,100})", sanitized_content or "")}
        if mentions:
            client = HttpClientSingleton.get_client()
            for username in mentions:
                try:
                    resp = await client.get("/auth/internal/users/lookup", params={"username": username})
                except httpx.HTTPError:
                    logger.debug("Mentioned user lookup failed", extra={"username": username})
                    continue
                if resp.status_code != 200:
                    logger.debug("Mentioned user not found", extra={"username": username})
                    continue
                mentioned = resp.json()
                mentioned_id = mentioned.get("id")
                if not mentioned_id or int(mentioned_id) == user_id:
                    continue
                await _notify(int(mentioned_id), "mention", f"{user_name} mentioned you in a comment")

        comment.author_avatar_url = await self._fetch_avatar_url(comment.author_id)  # type: ignore[attr-defined]

        return comment

    async def get_post_comments(self, post_id: int, db: AsyncSession, include_deleted: bool = False) -> list[Comment]:
        """Return comments for a post with vote and avatar enrichment.

    The method loads the post first, then enriches every comment with vote counts,
    avatar URLs, and upvoter summaries before returning the list.
    """
        post = await self.post_repository.get_by_id(post_id, db)
        if not post:
            raise AppException(
                message='Post not found',
                error_code='POST_NOT_FOUND',
                http_status=404,
                details={'post_id': str(post_id)},
            )
        comments = await self.comment_repository.get_for_post(post_id, db, include_deleted=include_deleted)
        avatar_cache: dict[int, str | None] = {}
        user_cache: dict[int, dict] = {}
        for comment in comments:
            comment.vote_count = await self.vote_repository.get_count('comment', comment.id, db)  # type: ignore[attr-defined]
            upvoter_ids = await self.vote_repository.get_upvoters('comment', comment.id, db)
            if upvoter_ids:
                upvoters = []
                for uid in upvoter_ids:
                    if uid not in user_cache:
                        # Always initialize to avoid KeyError later
                        user_cache[uid] = {'id': uid, 'username': f'user{uid}'}
                        
                        if uid not in avatar_cache:
                            avatar_cache[uid] = await self._fetch_avatar_url(uid)
                        
                        # Try to fetch real user data from auth service
                        client = HttpClientSingleton.get_client()
                        try:
                            resp = await client.get('/auth/users/public-batch', params={'ids': str(uid)})
                            if resp.status_code == 200:
                                users = resp.json() or []
                                if users:
                                    user_data = users[0]
                                    user_cache[uid] = {'id': user_data['id'], 'username': user_data['username']}
                        except Exception:
                            # If fetch fails, keep the default entry already set
                            pass
                    upvoters.append(user_cache[uid])
                comment.upvoters = upvoters  # type: ignore[attr-defined]
            else:
                comment.upvoters = []  # type: ignore[attr-defined]
            if comment.author_id not in avatar_cache:
                avatar_cache[comment.author_id] = await self._fetch_avatar_url(comment.author_id)
            comment.author_avatar_url = avatar_cache.get(comment.author_id)  # type: ignore[attr-defined]
        return comments

    async def update_comment(
        self,
        comment_id: int,
        payload: CommentUpdate,
        user_id: int,
        role: str,
        db: AsyncSession,
    ) -> Comment:
        """Update a comment after verifying ownership or role permissions.

    The service reuses the same permission rules as delete so ownership and
    moderator access stay consistent across comment mutations.
    """
        comment = await self.comment_repository.get_by_id(comment_id, db)
        if not comment:
            raise CommentNotFoundException(message='Comment not found', details={'comment_id': str(comment_id)})

        if not self.permission_service.can_modify(int(comment.author_id), int(user_id), role):
            logger.warning(
                'Permission denied',
                extra={'user_id': str(user_id), 'resource': f'comment:{comment_id}', 'action': 'update'},
            )
            raise UnauthorizedModificationException(
                message='You cannot edit this comment',
                details={'comment_id': str(comment_id), 'user_id': str(user_id)},
            )

        updated = await self.comment_repository.update(comment_id, sanitize_user_content(payload.content), db)
        updated.author_avatar_url = await self._fetch_avatar_url(updated.author_id)  # type: ignore[attr-defined]
        await log_audit_event(
            db,
            user_id=user_id,
            action='comment_updated',
            resource_type='comment',
            resource_id=updated.id,
            details={'role': role},
        )
        return updated

    async def delete_comment(self, comment_id: int, user_id: int, role: str, db: AsyncSession):
        """Soft-delete a comment after verifying permissions.

    The row is marked deleted instead of removed so audit history, reply chains,
    and moderation views can still reason about the original comment.
    """
        comment = await self.comment_repository.get_by_id(comment_id, db)
        if not comment:
            raise CommentNotFoundException(message='Comment not found', details={'comment_id': str(comment_id)})

        can_delete = int(comment.author_id) == int(user_id) or role in {'admin', 'moderator'}
        if not can_delete:
            logger.warning(
                'Permission denied',
                extra={'user_id': str(user_id), 'resource': f'comment:{comment_id}', 'action': 'delete'},
            )
            raise UnauthorizedModificationException(
                message='You cannot delete this comment',
                details={'comment_id': str(comment_id), 'user_id': str(user_id)},
            )

        await self.comment_repository.soft_delete(comment_id, db)
        logger.info(
            'Soft delete action',
            extra={'actor_id': str(user_id), 'target_id': str(comment_id), 'resource_type': 'comment'},
        )
        await log_audit_event(
            db,
            user_id=user_id,
            action='comment_deleted',
            resource_type='comment',
            resource_id=comment_id,
            details={'role': role},
        )
