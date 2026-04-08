
"""Media upload application exceptions."""

from app.core.exceptions import AppException


class MediaUploadException(AppException):
    def __init__(self, message: str = "Media upload failed", details: dict | None = None):
        super().__init__(message=message, error_code="MEDIA_UPLOAD_FAILED", http_status=400, details=details)


class InvalidContentException(AppException):
    def __init__(self, message: str = "Invalid content", details: dict | None = None):
        super().__init__(message=message, error_code="INVALID_CONTENT", http_status=400, details=details)
