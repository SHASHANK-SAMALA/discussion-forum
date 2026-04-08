
"""Vote-specific application exceptions."""

from app.core.exceptions import AppException


class VoteNotFoundException(AppException):
    def __init__(self, message: str = "Vote not found", details: dict | None = None):
        super().__init__(message=message, error_code="VOTE_NOT_FOUND", http_status=404, details=details)


class DuplicateVoteException(AppException):
    def __init__(self, message: str = "Duplicate vote", details: dict | None = None):
        super().__init__(message=message, error_code="DUPLICATE_VOTE", http_status=409, details=details)
