"""Query filters for post visibility in forum-service.

The helper keeps the soft-delete predicate close to the post model so list and
lookup queries can share the same rule.
"""

from app.modules.posts.models import Post


def not_deleted_posts(statement):
    """Exclude posts marked as deleted from a SQLAlchemy statement.

The helper is used by repository queries that should only expose active posts
to normal users.
"""
    return statement.where(Post.is_deleted.is_(False))
