
"""Comment request and response schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class CommentCreate(BaseModel):
    post_id: int
    content: str = Field(..., min_length=1)
    parent_id: int | None = None


class CommentCreateInPost(BaseModel):
    content: str = Field(..., min_length=1)
    parent_id: int | None = None


class CommentUpdate(BaseModel):
    content: str = Field(..., min_length=1)


class CommentResponse(BaseModel):
    id: int
    post_id: int
    author_id: int
    author_name: str
    author_avatar_url: str | None = None
    content: str
    parent_id: int | None
    vote_count: int = 0
    upvoters: list[dict] = Field(default_factory=list)
    is_deleted: bool
    created_at: datetime
    replies: list['CommentResponse'] = []

    class Config:
        from_attributes = True


CommentResponse.model_rebuild()


class CommentListResponse(BaseModel):
    items: list[CommentResponse]
