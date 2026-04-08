
"""Role-based permission checks for auth-service.

This module keeps the small set of role checks used by routers and services in
one place so the auth rules stay explicit.
"""


class PermissionService:
    """Centralize simple role checks used by routers and services.

The class only answers role questions, which makes it easy to reuse in any
layer that needs a quick authorization check.
"""

    @staticmethod
    def is_admin(role: str) -> bool:
        """Return True when the role has admin privileges.

    Admin is the strict top-level role used for privileged actions.
    """
        return role == "admin"

    @staticmethod
    def is_moderator_or_admin(role: str) -> bool:
        """Return True when the role can perform moderator-level actions.

    Moderators are treated as a superset of normal users for the actions that the
    API allows them to perform.
    """
        return role in {"admin", "moderator"}
