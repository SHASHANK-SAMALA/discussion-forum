
"""Comment endpoints for forum-service.

This router owns the public comment lifecycle for posts. It keeps the
request-layer validation thin and delegates permission checks, persistence,
and enrichment to the comment service.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user, get_optional_current_user
from app.core.events import publish_event
from app.modules.comments.exceptions import UnauthorizedModificationException
from app.modules.comments.schemas import CommentCreate, CommentListResponse, CommentResponse, CommentUpdate
from app.shared.service_factory import build_comment_service, resolve_post_by_ref

router = APIRouter(prefix='/comments', tags=['Comments'])


@router.post('', response_model=CommentResponse, status_code=201)
async def create_comment(
    payload: CommentCreate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a top-level comment on a post.

The service handles sanitization, persistence, mention detection, and
notification fan-out before the response is serialized.
"""
    service = build_comment_service()
    comment = await service.add_comment(payload, current_user['id'], current_user['name'], db)
    return CommentResponse(**comment.__dict__)


@router.get('/post/{post_ref}', response_model=CommentListResponse)
async def get_post_comments(
    post_ref: str,
    include_deleted: bool = Query(False),
    current_user: dict | None = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Return comments for a post, optionally including deleted ones for admins.

Regular users only see active comments. Admins may request the deleted rows
when they need to review moderation history.
"""
    if include_deleted and (not current_user or current_user.get('role') != 'admin'):
        raise UnauthorizedModificationException(message='Admin access required for include_deleted')

    post = await resolve_post_by_ref(post_ref, db)
    service = build_comment_service()
    comments = await service.get_post_comments(post.id, db, include_deleted=include_deleted)
    return CommentListResponse(items=[CommentResponse(**comment.__dict__) for comment in comments])


@router.put('/{comment_id}', response_model=CommentResponse)
async def update_comment(
    comment_id: int,
    payload: CommentUpdate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a comment and publish the update event.

The router resolves the post reference after the update so the emitted stream
event includes the post and thread identifiers expected by downstream workers.
"""
    service = build_comment_service()
    comment = await service.update_comment(comment_id, payload, current_user['id'], current_user['role'], db)
    post = await resolve_post_by_ref(str(comment.post_id), db)
    await publish_event(
        'comment_updated',
        {'post_id': post.id, 'thread_id': post.thread_id, 'comment_id': comment.id, 'parent_id': comment.parent_id},
    )
    return CommentResponse(**comment.__dict__)


@router.delete('/{comment_id}', status_code=204)
async def delete_comment(
    comment_id: int,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Soft-delete a comment and publish the delete event.

The comment is removed through the service layer first, then the router emits
the deletion event only when the original row still exists.
"""
    service = build_comment_service()
    comment = await service.comment_repository.get_by_id(comment_id, db)
    await service.delete_comment(comment_id, current_user['id'], current_user['role'], db)
    if not comment:
        return

    post = await resolve_post_by_ref(str(comment.post_id), db)
    await publish_event(
        'comment_deleted',
        {'post_id': post.id, 'thread_id': post.thread_id, 'comment_id': comment.id, 'parent_id': comment.parent_id},
    )
