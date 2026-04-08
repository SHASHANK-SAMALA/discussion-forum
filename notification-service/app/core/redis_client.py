
"""Shared Redis client factory for notification-service."""

from redis.asyncio import Redis

from app.config import settings


class RedisClientSingleton:
    _client: Redis | None = None

    @classmethod
    def get_client(cls) -> Redis:
        if cls._client is None:
            cls._client = Redis.from_url(settings.REDIS_URL, decode_responses=True)
        return cls._client

