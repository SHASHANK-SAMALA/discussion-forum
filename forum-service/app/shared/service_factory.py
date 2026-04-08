
"""Factory helpers for forum-service application services.

This module keeps the common service constructors in one place so routers and
other helpers can build the same dependency graph consistently.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.comments.repository import CommentRepository
from app.modules.comments.service import CommentService
from app.modules.posts.repository import PostRepository
from app.modules.posts.service import PostService
from app.modules.search.repository import SearchRepository
from app.modules.search.service import SearchService
from app.modules.votes.repository import VoteRepository
from app.modules.votes.service import VoteService
from app.shared.permission_service import get_admin_permission_service


def build_post_service() -> PostService:
    """Create a post service with its default dependencies.

The helper wires the repository and permission service that post flows need.
"""
    return PostService(PostRepository(), get_admin_permission_service())


def build_comment_service() -> CommentService:
    """Create a comment service with its default dependencies.

Comment flows need both comment and post repositories so reply validation can
check parent posts and comment ancestry.
"""
    return CommentService(CommentRepository(), PostRepository(), get_admin_permission_service())


def build_vote_service() -> VoteService:
    """Create a vote service with its default dependencies.

The vote service only needs its repositories, so the constructor stays small.
"""
    return VoteService(VoteRepository(), PostRepository(), CommentRepository())


def build_search_service() -> SearchService:
    """Create a search service with its default dependencies.

Search currently only needs the search repository, so the factory remains
straightforward.
"""
    return SearchService(SearchRepository())


async def resolve_post_by_ref(post_ref: str, db: AsyncSession):
    """Resolve a post by numeric ID or thread ID.

This helper lets routers accept either public thread references or internal
numeric IDs without duplicating the lookup logic.
"""
    post_service = build_post_service()
    return await post_service.get_post_by_ref(post_ref, db)


async def get_post_by_id(post_id: int, db: AsyncSession):
    """Fetch a post directly by numeric ID.

This is the simplest lookup path and is mostly used by internal service code.
"""
    return await PostRepository().get_by_id(post_id, db)


async def get_comment_by_id(comment_id: int, db: AsyncSession):
    """Fetch a comment directly by numeric ID.

The helper mirrors the post lookup so the call sites stay symmetrical.
"""
    return await CommentRepository().get_by_id(comment_id, db)


async def enrich_posts(posts, db: AsyncSession) -> list[dict]:
    """Return enriched post dictionaries for a list of ORM posts.

The helper lets callers reuse the post service's batch enrichment logic even
when they already have ORM instances in hand.
"""
    post_service = build_post_service()
    return [await post_service.enrich_post(post, db) for post in posts]
