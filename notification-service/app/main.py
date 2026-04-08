
"""FastAPI application entrypoint for notification-service.

This module wires the notification API, websocket handler, database startup,
and Redis consumer into one FastAPI application instance.
"""

import asyncio
import contextlib
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import text

from app.api.notifications import router as notifications_router
from app.consumers.notification_consumer import NotificationConsumer
from app.core.database import init_db
from app.core.exception_handlers import register_exception_handlers
from app.core.logger import get_logger
from app.core.middleware import register_middleware
from app.core.redis_client import RedisClientSingleton
from app.repositories.notification_repository import NotificationRepository
from app.services.notification_service import NotificationService
from app.ws.handler import router as ws_router
from app.ws.manager import ConnectionManager

logger = get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Start the database, connection manager, and Redis consumer on launch.

The lifespan hook builds the runtime state once and tears the consumer down on
shutdown so background work does not outlive the application.
"""
    logger.info("Service startup", extra={"service": "notification-service"})
    await init_db()

    from app.core.database import AsyncSessionFactory

    app.state.db_session_factory = AsyncSessionFactory
    app.state.connection_manager = ConnectionManager()
    app.state.notification_repository = NotificationRepository()
    app.state.notification_service = NotificationService(
        app.state.notification_repository,
        app.state.connection_manager,
    )

    consumer = NotificationConsumer(app, app.state.notification_service)
    task = asyncio.create_task(consumer.start())
    try:
        yield
    finally:
        task.cancel()
        with contextlib.suppress(asyncio.CancelledError, Exception):
            await task
        logger.info("Service shutdown", extra={"service": "notification-service"})


app = FastAPI(title="Notification Service", version="1.0.0", lifespan=lifespan)

register_middleware(app)
register_exception_handlers(app)
app.include_router(notifications_router)
app.include_router(ws_router)


@app.get("/")
async def root():
    """Return a simple service status message.

This is a lightweight root endpoint for local checks and proxied requests.
"""
    return {"message": "Notification service is running"}


@app.get("/health")
async def health() -> dict:
    """Report database and Redis health for the notification service.

Both dependencies must be reachable for the service to report a fully healthy
state.
"""
    db_ok = False
    redis_ok = False
    try:
        async with app.state.db_session_factory() as db:
            await db.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False

    try:
        redis = RedisClientSingleton.get_client()
        redis_ok = bool(await redis.ping())
    except Exception:
        redis_ok = False

    status_value = "ok" if db_ok and redis_ok else "degraded"
    return {
        "status": status_value,
        "db": "up" if db_ok else "down",
        "redis": "up" if redis_ok else "down",
    }
