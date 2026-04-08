
"""FastAPI application entrypoint for forum-service."""

"""FastAPI application entrypoint for forum-service."""

import uuid
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

from app.config import settings
from app.core.database import engine
from app.core.exceptions import AppException, InternalServerException
from app.core.logger import get_logger
from app.core.redis_client import RedisClientSingleton
from app.core.request_context import get_request_id, set_request_id
from app.modules.comments.router import router as comments_router
from app.modules.media.router import router as media_router
from app.modules.posts.router import router as posts_router
from app.modules.search.router import router as search_router
from app.modules.votes.router import router as votes_router

logger = get_logger()


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Log service startup and shutdown around the FastAPI lifespan."""
    logger.info("Service startup", extra={"service": "forum-service"})
    yield
    logger.info("Service shutdown", extra={"service": "forum-service"})


app = FastAPI(title='Forum Service', version='1.0.0', lifespan=lifespan)


@app.middleware('http')
async def correlation_id_middleware(request: Request, call_next):
    """Attach a request ID to the current request and response headers."""
    request_id = request.headers.get('X-Request-ID') or str(uuid.uuid4())
    set_request_id(request_id)
    response = await call_next(request)
    response.headers['X-Request-ID'] = request_id
    return response

app.include_router(posts_router, prefix='/forum')
app.include_router(comments_router, prefix='/forum')
app.include_router(votes_router, prefix='/forum')
app.include_router(search_router, prefix='/forum')
app.include_router(media_router)

uploads_path = Path(settings.UPLOAD_DIR)
uploads_path.mkdir(parents=True, exist_ok=True)
app.mount('/uploads', StaticFiles(directory=str(uploads_path)), name='uploads')


def build_error_response(exc: AppException) -> dict:
    """Build the standard JSON error payload returned by the API."""
    return {
        'error': True,
        'error_code': exc.error_code,
        'message': exc.message,
        'details': exc.details,
        'correlation_id': get_request_id() or 'no-correlation-id',
        'timestamp': datetime.now(UTC).isoformat().replace('+00:00', 'Z'),
    }


@app.exception_handler(AppException)
async def app_exception_handler(_: Request, exc: AppException):
    return JSONResponse(status_code=exc.http_status, content=build_error_response(exc))


@app.exception_handler(Exception)
async def unhandled_exception_handler(_: Request, exc: Exception):
    logger.critical('Unhandled exception', exc_info=exc)
    internal_exc = InternalServerException(message='An unexpected error occurred')
    return JSONResponse(status_code=500, content=build_error_response(internal_exc))


@app.get('/')
async def root():
    """Return a simple health message for the service root."""
    return {'message': 'Forum service is running'}


@app.get('/forum/')
async def forum_root():
    """Return a forum-specific root message for proxied requests."""
    return {'message': 'Forum service is running'}


@app.get('/health')
async def health() -> dict:
    """Report whether the database and Redis connection are healthy."""
    db_ok = False
    redis_ok = False

    try:
        async with engine.connect() as conn:
            await conn.execute(text('SELECT 1'))
        db_ok = True
    except Exception:
        db_ok = False

    try:
        redis = RedisClientSingleton.get_client()
        pong = await redis.ping()
        redis_ok = bool(pong)
    except Exception:
        redis_ok = False

    status_value = 'ok' if db_ok and redis_ok else 'degraded'
    return {
        'status': status_value,
        'db': 'up' if db_ok else 'down',
        'redis': 'up' if redis_ok else 'down',
    }
