
"""Permission strategies used to control post and comment edits."""

from abc import ABC, abstractmethod


class PermissionStrategy(ABC):

    @abstractmethod
    def can_modify(self, owner_id: int, user_id: int, role: str) -> bool:
        raise NotImplementedError


class AuthorPermission(PermissionStrategy):
    def can_modify(self, owner_id: int, user_id: int, role: str) -> bool:
        return owner_id == user_id


class AdminPermission(PermissionStrategy):
    def can_modify(self, owner_id: int, user_id: int, role: str) -> bool:
        return owner_id == user_id or role in {'admin', 'moderator'}
