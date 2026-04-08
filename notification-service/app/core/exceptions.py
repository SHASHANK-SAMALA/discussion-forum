
"""Custom exceptions for notification-service."""

class AppException(Exception):
    """Base exception that carries API error metadata."""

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


class NotificationNotFoundException(AppException):
    """Raised when a notification cannot be found."""

    def __init__(self, message: str = "Notification not found", details: dict | None = None) -> None:
        super().__init__(
            message=message,
            error_code="NOTIFICATION_NOT_FOUND",
            http_status=404,
            details=details,
        )


class StreamConsumerException(AppException):
    """Raised when Redis stream consumption fails."""

    def __init__(self, message: str = "Stream consumer error", details: dict | None = None) -> None:
        super().__init__(
            message=message,
            error_code="STREAM_CONSUMER_ERROR",
            http_status=503,
            details=details,
        )


class WebSocketConnectionException(AppException):
    """Raised when a websocket connection cannot be established or used."""

    def __init__(self, message: str = "WebSocket connection error", details: dict | None = None) -> None:
        super().__init__(
            message=message,
            error_code="WEBSOCKET_CONNECTION_ERROR",
            http_status=503,
            details=details,
        )


class ServiceUnavailableException(AppException):
    """Raised when notification infrastructure is unavailable."""

    def __init__(self, message: str = "Service unavailable", details: dict | None = None) -> None:
        super().__init__(message=message, error_code="SERVICE_UNAVAILABLE", http_status=503, details=details)


class RateLimitExceededException(AppException):
    """Raised when request volume exceeds the configured limit."""

    def __init__(self, message: str = "Rate limit exceeded", details: dict | None = None) -> None:
        super().__init__(message=message, error_code="RATE_LIMIT_EXCEEDED", http_status=429, details=details)


class ValidationException(AppException):
    """Raised when notification input validation fails."""

    def __init__(self, message: str = "Validation failed", details: dict | None = None) -> None:
        super().__init__(message=message, error_code="VALIDATION_ERROR", http_status=422, details=details)


class InternalServerException(AppException):
    """Raised for unexpected notification-service failures."""

    def __init__(self, message: str = "Internal server error", details: dict | None = None) -> None:
        super().__init__(message=message, error_code="INTERNAL_SERVER_ERROR", http_status=500, details=details)
