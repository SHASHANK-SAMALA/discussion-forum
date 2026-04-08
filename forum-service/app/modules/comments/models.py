
"""Comment ORM model."""

from datetime import UTC, datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class Comment(Base):
    __tablename__ = 'comments'

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey('posts.id', ondelete='CASCADE'), nullable=False, index=True)
    author_id = Column(Integer, nullable=False)
    author_name = Column(String(100), nullable=False)
    content = Column(Text, nullable=False)
    parent_id = Column(Integer, ForeignKey('comments.id', ondelete='SET NULL'), nullable=True, index=True)
    is_deleted = Column(Boolean, default=False, nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    post = relationship('Post', back_populates='comments')
    parent = relationship('Comment', remote_side='Comment.id', back_populates='replies', foreign_keys=[parent_id])
    replies = relationship('Comment', back_populates='parent', foreign_keys=[parent_id], cascade='all')

    def soft_delete(self) -> None:
        self.is_deleted = True
        self.deleted_at = datetime.now(UTC)
