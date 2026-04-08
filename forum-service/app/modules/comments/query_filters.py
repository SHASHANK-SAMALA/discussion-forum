"""Query filters for comment visibility in forum-service.

The helper keeps the soft-delete predicate close to the comment model so the
repository and service code can reuse the same visibility rule.
"""

from app.modules.comments.models import Comment


def not_deleted_comments(statement):
    """Exclude comments marked as deleted from a SQLAlchemy statement.

The filter is applied to list and lookup queries that should only surface
active comment rows.
"""
    return statement.where(Comment.is_deleted.is_(False))
