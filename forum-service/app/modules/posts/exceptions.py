
"""Post-specific application exceptions."""

from app.core.exceptions import AppException


class PostNotFoundException(AppException):
    def __init__(self, message: str = "Post not found", details: dict | None = None):
        super().__init__(message=message, error_code="POST_NOT_FOUND", http_status=404, details=details)


class PostDeletedException(AppException):
    def __init__(self, message: str = "Post has been deleted", details: dict | None = None):
        super().__init__(message=message, error_code="POST_DELETED", http_status=410, details=details)


class UnauthorizedModificationException(AppException):
    def __init__(self, message: str = "Unauthorized modification", details: dict | None = None):
        super().__init__(message=message, error_code="UNAUTHORIZED_MODIFICATION", http_status=403, details=details)


class InvalidContentException(AppException):
    def __init__(self, message: str = "Invalid content", details: dict | None = None):
        super().__init__(message=message, error_code="INVALID_CONTENT", http_status=400, details=details)
