
"""Vote endpoints for forum-service."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.events import notify_user, publish_event
from app.modules.votes.schemas import VoteCreate, VoteResponse
from app.shared.service_factory import build_vote_service, get_comment_by_id, get_post_by_id

router = APIRouter(prefix='/votes', tags=['Votes'])


@router.post('', response_model=VoteResponse)
async def cast_vote(
    payload: VoteCreate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Cast or update a vote and publish any resulting events."""
    service = build_vote_service()
    result = await service.vote(payload, current_user['id'], db)
    action = result.get("action")
    should_emit = action != 'unchanged'

    event_data = {"target_type": payload.target_type, "target_id": payload.target_id, "score": result.get("score")}
    
    if payload.target_type == 'post':
        post = await get_post_by_id(payload.target_id, db)
        if post:
            event_data["post_id"] = post.id
            event_data["thread_id"] = post.thread_id
            if should_emit and payload.value == 1 and int(post.author_id) != int(current_user['id']):
                actor_name = current_user.get('name') or current_user.get('username') or 'Someone'
                await notify_user(
                    user_id=int(post.author_id),
                    kind='post_upvote',
                    message=f"{actor_name} upvoted your post",
                    actor_id=int(current_user['id']),
                    actor_name=actor_name,
                    post_id=post.id,
                    thread_id=post.thread_id,
                )
    else:
        comment = await get_comment_by_id(payload.target_id, db)
        if comment:
            event_data["post_id"] = comment.post_id
            post = await get_post_by_id(comment.post_id, db)
            if post:
                event_data["thread_id"] = post.thread_id
            if should_emit and payload.value == 1 and int(comment.author_id) != int(current_user['id']):
                actor_name = current_user.get('name') or current_user.get('username') or 'Someone'
                await notify_user(
                    user_id=int(comment.author_id),
                    kind='comment_upvote',
                    message=f"{actor_name} upvoted your comment",
                    actor_id=int(current_user['id']),
                    actor_name=actor_name,
                    post_id=comment.post_id,
                    comment_id=comment.id,
                    thread_id=post.thread_id if post else None,
                )

    if should_emit:
        await publish_event(
            "vote_update",
            event_data,
        )
    return VoteResponse(**result)


@router.get('/{target_type}/{target_id}/upvoters')
async def get_upvoters(
    target_type: str,
    target_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Return the users who upvoted the given target."""
    service = build_vote_service()
    users = await service.get_upvoters(target_type, target_id, db)
    return {"users": users}
