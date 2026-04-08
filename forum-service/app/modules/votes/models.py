
"""Vote ORM model."""

from sqlalchemy import Column, DateTime, Integer, SmallInteger, String, UniqueConstraint
from sqlalchemy.sql import func

from app.core.database import Base


class Vote(Base):
    __tablename__ = 'votes'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    target_type = Column(String(10), nullable=False)
    target_id = Column(Integer, nullable=False)
    value = Column(SmallInteger, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        UniqueConstraint('user_id', 'target_type', 'target_id', name='uq_votes_user_target'),
    )
