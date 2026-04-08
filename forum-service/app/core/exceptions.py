
"""Custom application exceptions for forum-service."""

class AppException(Exception):
    def __init__(
        self,
        message: str,
        error_code: str,
        http_status: int,
        details: dict | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.http_status = http_status
        self.details = details or {}


class ServiceUnavailableException(AppException):
    def __init__(self, message: str = "Service unavailable", details: dict | None = None) -> None:
        super().__init__(message=message, error_code="SERVICE_UNAVAILABLE", http_status=503, details=details)


class RateLimitExceededException(AppException):
    def __init__(self, message: str = "Rate limit exceeded", details: dict | None = None) -> None:
        super().__init__(message=message, error_code="RATE_LIMIT_EXCEEDED", http_status=429, details=details)


class ValidationException(AppException):
    def __init__(self, message: str = "Validation failed", details: dict | None = None) -> None:
        super().__init__(message=message, error_code="VALIDATION_ERROR", http_status=422, details=details)


class InternalServerException(AppException):
    def __init__(self, message: str = "Internal server error", details: dict | None = None) -> None:
        super().__init__(message=message, error_code="INTERNAL_SERVER_ERROR", http_status=500, details=details)
