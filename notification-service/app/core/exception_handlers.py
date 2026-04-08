"""Exception handlers for notification-service."""

from datetime import UTC, datetime

from fastapi.responses import JSONResponse

from app.core.exceptions import AppException, InternalServerException
from app.core.logger import get_logger
from app.core.request_context import get_request_id

logger = get_logger()


def build_error_response(exc: AppException) -> dict:
    return {
        "error": True,
        "error_code": exc.error_code,
        "message": exc.message,
        "details": exc.details,
        "correlation_id": get_request_id() or "no-correlation-id",
        "timestamp": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
    }


def register_exception_handlers(app):
    @app.exception_handler(AppException)
    async def app_exception_handler(_, exc: AppException):
        return JSONResponse(status_code=exc.http_status, content=build_error_response(exc))

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(_, exc: Exception):
        logger.critical("Unhandled exception", exc_info=exc)
        internal_exc = InternalServerException(message="An unexpected error occurred")
        return JSONResponse(status_code=500, content=build_error_response(internal_exc))
