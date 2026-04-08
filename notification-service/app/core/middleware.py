"""Middleware registration for notification-service request correlation."""

import uuid

from app.core.request_context import set_request_id


def register_middleware(app):
    @app.middleware("http")
    async def correlation_id_middleware(request, call_next):
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        set_request_id(request_id)
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response
