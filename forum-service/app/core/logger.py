
"""Structured JSON logging for forum-service."""

import json
import logging
import os
import threading
import traceback
from datetime import UTC, datetime
from typing import Any

from app.core.request_context import get_request_id


class StructuredJsonLogger:
    _instance: "StructuredJsonLogger | None" = None
    _lock = threading.Lock()

    def __new__(cls) -> "StructuredJsonLogger":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        if getattr(self, "_initialized", False):
            return

        self._service_name = "forum-service"
        default_level = self._default_log_level()
        configured_level = os.getenv("LOG_LEVEL", default_level).upper()
        log_level = getattr(logging, configured_level, logging.INFO)

        self._logger = logging.getLogger(self._service_name)
        self._logger.setLevel(log_level)
        self._logger.propagate = False

        if not self._logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(logging.Formatter("%(message)s"))
            self._logger.addHandler(handler)

        self._initialized = True

    def _default_log_level(self) -> str:
        env = (os.getenv("ENVIRONMENT") or os.getenv("APP_ENV") or os.getenv("ENV") or "development").lower()
        return "INFO" if env == "production" else "DEBUG"

    def _timestamp(self) -> str:
        return datetime.now(UTC).isoformat().replace("+00:00", "Z")

    def _serialize_exception(self, exc_info: BaseException) -> dict[str, Any]:
        return {
            "type": type(exc_info).__name__,
            "message": str(exc_info),
            "traceback": "".join(traceback.format_exception(type(exc_info), exc_info, exc_info.__traceback__)),
        }

    def _emit(
        self,
        level: int,
        level_name: str,
        message: str,
        extra: dict[str, Any] | None = None,
        exc_info: BaseException | None = None,
    ) -> None:
        payload: dict[str, Any] = {
            "timestamp": self._timestamp(),
            "level": level_name,
            "service": self._service_name,
            "correlation_id": get_request_id() or "no-correlation-id",
            "message": message,
            "extra": extra or {},
        }

        if exc_info is not None:
            payload["exception"] = self._serialize_exception(exc_info)

        self._logger.log(level, json.dumps(payload, ensure_ascii=True, default=str))

    def debug(self, message: str, extra: dict[str, Any] | None = None) -> None:
        self._emit(logging.DEBUG, "DEBUG", message, extra=extra)

    def info(self, message: str, extra: dict[str, Any] | None = None) -> None:
        self._emit(logging.INFO, "INFO", message, extra=extra)

    def warning(self, message: str, extra: dict[str, Any] | None = None) -> None:
        self._emit(logging.WARNING, "WARNING", message, extra=extra)

    def error(
        self,
        message: str,
        extra: dict[str, Any] | None = None,
        exc_info: BaseException | None = None,
    ) -> None:
        self._emit(logging.ERROR, "ERROR", message, extra=extra, exc_info=exc_info)

    def critical(
        self,
        message: str,
        extra: dict[str, Any] | None = None,
        exc_info: BaseException | None = None,
    ) -> None:
        self._emit(logging.CRITICAL, "CRITICAL", message, extra=extra, exc_info=exc_info)


def get_logger() -> StructuredJsonLogger:
    return StructuredJsonLogger()
