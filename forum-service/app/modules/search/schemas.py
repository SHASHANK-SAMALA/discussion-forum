
"""Search request and response schemas."""

from datetime import date

from pydantic import BaseModel

from app.modules.posts.schemas import PostResponse


class SearchQuery(BaseModel):
    q: str | None = None
    tag: str | None = None
    from_date: date | None = None
    to_date: date | None = None
    page: int = 1
    per_page: int = 20


class SearchResponse(BaseModel):
    items: list[PostResponse]
