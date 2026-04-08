
"""Custom application exceptions for auth-service."""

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


class UserNotFoundException(AppException):
    """Raised when a requested user cannot be found."""

    def __init__(self, message: str = "User not found", details: dict | None = None) -> None:
        super().__init__(message=message, error_code="USER_NOT_FOUND", http_status=404, details=details)


class UserAlreadyExistsException(AppException):
    """Raised when a register attempt uses an existing email."""

    def __init__(self, message: str = "User already exists", details: dict | None = None) -> None:
        super().__init__(message=message, error_code="USER_ALREADY_EXISTS", http_status=409, details=details)


class InvalidCredentialsException(AppException):
    """Raised when login credentials do not match a user account."""

    def __init__(self, message: str = "Invalid credentials", details: dict | None = None) -> None:
        super().__init__(message=message, error_code="INVALID_CREDENTIALS", http_status=401, details=details)


class TokenExpiredException(AppException):
    """Raised when a JWT has expired."""

    def __init__(self, message: str = "Token expired", details: dict | None = None) -> None:
        super().__init__(message=message, error_code="TOKEN_EXPIRED", http_status=401, details=details)


class TokenInvalidException(AppException):
    """Raised when a JWT is malformed, missing, or otherwise invalid."""

    def __init__(self, message: str = "Token invalid", details: dict | None = None) -> None:
        super().__init__(message=message, error_code="TOKEN_INVALID", http_status=401, details=details)


class InsufficientPermissionsException(AppException):
    """Raised when the current user does not have the required role."""

    def __init__(self, message: str = "Insufficient permissions", details: dict | None = None) -> None:
        super().__init__(message=message, error_code="INSUFFICIENT_PERMISSIONS", http_status=403, details=details)


class AccountDeletedException(AppException):
    """Raised when an operation targets a deleted account."""

    def __init__(self, message: str = "Account deleted", details: dict | None = None) -> None:
        super().__init__(message=message, error_code="ACCOUNT_DELETED", http_status=403, details=details)


class ServiceUnavailableException(AppException):
    """Raised when a required internal service is unavailable."""

    def __init__(self, message: str = "Service unavailable", details: dict | None = None) -> None:
        super().__init__(message=message, error_code="SERVICE_UNAVAILABLE", http_status=503, details=details)


class RateLimitExceededException(AppException):
    """Raised when a client exceeds the allowed request rate."""

    def __init__(self, message: str = "Rate limit exceeded", details: dict | None = None) -> None:
        super().__init__(message=message, error_code="RATE_LIMIT_EXCEEDED", http_status=429, details=details)


class ValidationException(AppException):
    """Raised when input validation fails in a business rule."""

    def __init__(self, message: str = "Validation failed", details: dict | None = None) -> None:
        super().__init__(message=message, error_code="VALIDATION_ERROR", http_status=422, details=details)


class InternalServerException(AppException):
    """Raised for unexpected server-side failures."""

    def __init__(self, message: str = "Internal server error", details: dict | None = None) -> None:
        super().__init__(message=message, error_code="INTERNAL_SERVER_ERROR", http_status=500, details=details)
