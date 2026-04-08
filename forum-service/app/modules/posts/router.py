
"""Post endpoints for forum-service.

This module exposes the public post and post-comment API. It handles routing,
request validation, and event publication while the business rules stay in the
service layer.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user, get_optional_current_user
from app.core.events import publish_event
from app.modules.posts.exceptions import UnauthorizedModificationException
from app.modules.posts.schemas import PostCreate, PostDetailResponse, PostListResponse, PostResponse, PostUpdate
from app.shared.comment_contracts import CommentCreate, CommentCreateInPost, CommentResponse
from app.shared.service_factory import build_comment_service, build_post_service

router = APIRouter(prefix='/posts', tags=['Posts'])


@router.post('', response_model=PostResponse, status_code=201)
async def create_post(
    payload: PostCreate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new post and emit the corresponding stream event.

The handler creates the post, enriches the response, and then publishes the
new-post stream event for downstream consumers.
"""
    service = build_post_service()
    post = await service.create_post(payload, current_user['id'], current_user['name'], db)
    enriched = await service.enrich_post(post, db)
    await publish_event("new_post", {"post_id": enriched["id"], "thread_id": enriched["thread_id"]})
    return PostResponse(**enriched)


@router.get('', response_model=PostListResponse)
async def list_posts(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=50),
    sort: str = Query('latest', pattern='^(latest|popular|trending|top)$'),
    include_deleted: bool = Query(False),
    current_user: dict | None = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Return paginated posts with optional admin-only deleted visibility.

Deleted rows remain hidden unless an admin explicitly asks for them. The
service still performs the pagination and enrichment work.
"""
    if include_deleted and (not current_user or current_user.get('role') != 'admin'):
        raise UnauthorizedModificationException(message='Admin access required for include_deleted')

    service = build_post_service()
    posts, total = await service.list_posts(page, per_page, sort, db, include_deleted=include_deleted)
    items = [PostResponse(**post) for post in posts]

    return PostListResponse(items=items, total=total, page=page, per_page=per_page)


@router.get('/user/{username}', response_model=PostListResponse)
async def list_user_posts(
    username: str,
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=50),
    include_deleted: bool = Query(False),
    current_user: dict | None = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Return posts authored by a specific username.

This uses the same enrichment path as the main list endpoint so the response
shape stays identical across browsing and profile views.
"""
    if include_deleted and (not current_user or current_user.get('role') != 'admin'):
        raise UnauthorizedModificationException(message='Admin access required for include_deleted')

    service = build_post_service()
    posts, total = await service.list_posts_by_username(
        username,
        page,
        per_page,
        db,
        include_deleted=include_deleted,
    )
    items = [PostResponse(**post) for post in posts]

    return PostListResponse(items=items, total=total, page=page, per_page=per_page)


@router.get('/{post_ref}', response_model=PostDetailResponse)
async def get_post(post_ref: str, db: AsyncSession = Depends(get_db)):
    """Return one post by numeric ID or thread ID.

The service resolves the reference format and returns the enriched post
payload expected by the frontend.
"""
    service = build_post_service()
    post = await service.get_post_by_ref(post_ref, db)
    enriched = await service.enrich_post(post, db)
    return PostDetailResponse(**enriched)


@router.put('/{post_ref}', response_model=PostResponse)
async def update_post(
    post_ref: str,
    payload: PostUpdate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a post and publish the update event.

After the permission check and update, the router emits the updated payload
metadata so stream consumers can react to the change.
"""
    service = build_post_service()
    post = await service.get_post_by_ref(post_ref, db)
    post = await service.update_post(post.id, payload, current_user['id'], current_user['role'], db)
    enriched = await service.enrich_post(post, db)
    await publish_event('post_updated', {'post_id': enriched['id'], 'thread_id': enriched['thread_id']})
    return PostResponse(**enriched)


@router.delete('/{post_ref}', status_code=204)
async def delete_post(
    post_ref: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Soft-delete a post and publish the delete event.

The event is emitted only after the row has been marked deleted, which keeps
the downstream feed in sync with the database state.
"""
    service = build_post_service()
    post = await service.get_post_by_ref(post_ref, db)
    await service.delete_post(post.id, current_user['id'], current_user['role'], db)
    await publish_event('post_deleted', {'post_id': post.id, 'thread_id': post.thread_id})


@router.post('/{post_ref}/comments', response_model=CommentResponse, status_code=201)
async def create_post_comment(
    post_ref: str,
    payload: CommentCreateInPost,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a comment under a post and publish the new-comment event.

The post reference is resolved first so the emitted event can include the
thread metadata used by notifications and websocket listeners.
"""
    post_service = build_post_service()
    post = await post_service.get_post_by_ref(post_ref, db)
    service = build_comment_service()
    normalized_payload = CommentCreate(
        post_id=post.id,
        content=payload.content,
        parent_id=payload.parent_id,
    )
    comment = await service.add_comment(normalized_payload, current_user['id'], current_user['name'], db)
    await publish_event(
        "new_comment",
        {"post_id": post.id, "thread_id": post.thread_id, "comment_id": comment.id, "parent_id": comment.parent_id},
    )
    return CommentResponse(**comment.__dict__)
