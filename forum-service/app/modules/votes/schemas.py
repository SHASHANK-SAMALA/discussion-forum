
"""Vote request and response schemas."""

from typing import Literal

from pydantic import BaseModel


class VoteCreate(BaseModel):
    target_type: Literal['post', 'comment']
    target_id: int
    value: Literal[1, -1]


class VoteResponse(BaseModel):
    action: str
    score: int
