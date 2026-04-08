
"""Role-based permission helpers for forum-service.

This module wraps the permission strategies used by post and comment flows so
the calling code does not need to know which strategy is active.
"""

from app.shared.permission_strategies import AdminPermission, AuthorPermission, PermissionStrategy


class PermissionService:
    """Wrap a permission strategy used by post and comment flows.

The wrapper keeps strategy selection separate from the common `can_modify`
check used across the forum service.
"""

    def __init__(self, strategy: PermissionStrategy):
        """Store the active permission strategy.

    The service simply delegates to the injected strategy after construction.
    """
        self.strategy = strategy

    def can_modify(self, owner_id: int, user_id: int, role: str) -> bool:
        """Return whether the current user can modify the target resource.

    This is the one permission question the routers and services actually need.
    """
        return self.strategy.can_modify(owner_id, user_id, role)


def get_author_permission_service() -> PermissionService:
    """Build a permission service that allows owners to modify their own content.

This strategy is used for user-owned resources where admins do not need an
override.
"""
    return PermissionService(AuthorPermission())


def get_admin_permission_service() -> PermissionService:
    """Build a permission service that allows admins to modify content.

This variant is used where moderation privileges should bypass the ownership
check.
"""
    return PermissionService(AdminPermission())
