
"""Shared HTTP client for service-to-service requests."""

import httpx

from app.config import settings
from app.core.request_context import get_request_id


async def _attach_request_id(request: httpx.Request) -> None:
    request_id = get_request_id()
    if request_id:
        request.headers["X-Request-ID"] = request_id


class HttpClientSingleton:
    _client: httpx.AsyncClient | None = None

    @classmethod
    def get_client(cls) -> httpx.AsyncClient:
        if cls._client is None:
            cls._client = httpx.AsyncClient(
                base_url=settings.AUTH_SERVICE_URL,
                timeout=10.0,
                headers={"X-Service-Key": settings.INTERNAL_SERVICE_KEY},
                event_hooks={"request": [_attach_request_id]},
            )
        return cls._client
