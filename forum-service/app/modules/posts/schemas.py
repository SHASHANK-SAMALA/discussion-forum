
"""Post request and response schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class PostCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=300)
    content: str = Field(..., min_length=1)
    tags: list[str] = Field(default_factory=list)


class PostUpdate(BaseModel):
    title: str | None = Field(None, min_length=2, max_length=300)
    content: str | None = None
    tags: list[str] | None = None


class PostResponse(BaseModel):
    id: int
    thread_id: str
    title: str
    content: str
    author_id: int
    author_name: str
    vote_count: int = 0
    comment_count: int = 0
    tags: list[str] = Field(default_factory=list)
    upvoters: list[dict] = Field(default_factory=list)
    is_deleted: bool
    created_at: datetime
    updated_at: datetime | None

    class Config:
        from_attributes = True


class PostDetailResponse(PostResponse):
    pass


class PostListResponse(BaseModel):
    items: list[PostResponse]
    total: int
    page: int
    per_page: int
