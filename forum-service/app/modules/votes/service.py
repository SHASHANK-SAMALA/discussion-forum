
"""Vote service logic for forum-service.

The service validates targets, records vote changes, and resolves upvoter data
for the API and downstream consumers.
"""

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.core.http_client import HttpClientSingleton
from app.modules.comments.repository import CommentRepository
from app.modules.posts.repository import PostRepository
from app.modules.votes.repository import VoteRepository
from app.modules.votes.schemas import VoteCreate


class VoteService:
    """Handle vote casting and upvoter lookups.

The service keeps the API-level checks separate from the repository queries so
vote logic remains easy to follow.
"""

    def __init__(
        self,
        vote_repository: VoteRepository,
        post_repository: PostRepository,
        comment_repository: CommentRepository,
    ):
        """Store the repositories used by vote operations."""
        self.vote_repository = vote_repository
        self.post_repository = post_repository
        self.comment_repository = comment_repository

    async def vote(self, payload: VoteCreate, user_id: int, db: AsyncSession) -> dict:
        """Record a vote and return the resulting action and score.

The method first confirms the target exists, then persists the vote change,
and finally recomputes the current score for the response payload.
"""
        if payload.target_type == 'post':
            post = await self.post_repository.get_by_id(payload.target_id, db)
            if not post:
                raise AppException(
                    message='Post not found',
                    error_code='POST_NOT_FOUND',
                    http_status=404,
                    details={'post_id': str(payload.target_id)},
                )
        else:
            comment = await self.comment_repository.get_by_id(payload.target_id, db)
            if not comment:
                raise AppException(
                    message='Comment not found',
                    error_code='COMMENT_NOT_FOUND',
                    http_status=404,
                    details={'comment_id': str(payload.target_id)},
                )

        action = await self.vote_repository.cast(
            user_id=user_id,
            target_type=payload.target_type,
            target_id=payload.target_id,
            value=payload.value,
            db=db,
        )

        score = await self.vote_repository.get_count(payload.target_type, payload.target_id, db)
        return {'action': action, 'score': score}

    async def get_upvoters(self, target_type: str, target_id: int, db: AsyncSession) -> list[dict]:
        """Return user summaries for the most recent upvoters on a target.

The method first resolves the user IDs from the vote table, then asks
auth-service for the public profile data needed by the frontend.
"""
        user_ids = await self.vote_repository.get_upvoters(target_type, target_id, db)
        if not user_ids:
            return []

        client = HttpClientSingleton.get_client()
        ids_str = ','.join(str(user_id) for user_id in user_ids)
        try:
            response = await client.get('/auth/users/public-batch', params={'ids': ids_str})
        except httpx.HTTPError:
            return []
        if response.status_code != 200:
            return []
        return response.json() or []
