
"""FastAPI application entrypoint for auth-service.

The module wires the auth routers, rate limiting, request correlation, and
startup seeding into one application instance.
"""

import uuid
from contextlib import asynccontextmanager
from datetime import UTC, datetime

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from sqlalchemy import text

from app.config import settings
from app.core.database import SessionFactory, engine
from app.core.exceptions import AppException, InternalServerException, RateLimitExceededException
from app.core.logger import get_logger
from app.core.request_context import get_request_id, set_request_id
from app.routers.admin_router import router as admin_router
from app.routers.auth_router import router as auth_router
from app.routers.user_router import router as user_router
from app.utils.seed import seed_default_admin, seed_default_users

logger = get_logger()


def get_real_ip(request: Request) -> str:
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "127.0.0.1"


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info("Service startup", extra={"service": "auth-service"})

    # Seed default admin if not exists
    async with SessionFactory() as session:
        await seed_default_admin(session)
        await seed_default_users(session)

    yield
    logger.info("Service shutdown", extra={"service": "auth-service"})


# Configure rate limiter
limiter = Limiter(key_func=get_real_ip, default_limits=["200/minute"])


def rate_limit_handler(request: Request, exc: RateLimitExceeded):
    app_exc = RateLimitExceededException(
        message="Too many requests, please try again later",
        details={"path": str(request.url.path)},
    )
    return JSONResponse(status_code=app_exc.http_status, content=build_error_response(app_exc))


def build_error_response(exc: AppException) -> dict:
    return {
        "error": True,
        "error_code": exc.error_code,
        "message": exc.message,
        "details": exc.details,
        "correlation_id": get_request_id() or "no-correlation-id",
        "timestamp": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
    }


app = FastAPI(
    title=settings.project_name,
    lifespan=lifespan,
    docs_url="/auth/docs",
    openapi_url="/auth/openapi.json",
)


@app.middleware("http")
async def correlation_id_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    set_request_id(request_id)
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


@app.exception_handler(AppException)
async def app_exception_handler(_: Request, exc: AppException):
    return JSONResponse(status_code=exc.http_status, content=build_error_response(exc))


@app.exception_handler(Exception)
async def unhandled_exception_handler(_: Request, exc: Exception):
    logger.critical("Unhandled exception", exc_info=exc)
    internal_exc = InternalServerException(message="An unexpected error occurred")
    return JSONResponse(status_code=500, content=build_error_response(internal_exc))


# Add rate limiting middleware
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, rate_limit_handler)
app.add_middleware(SlowAPIMiddleware)

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(admin_router)


@app.get("/", tags=["health"])
async def root():
    return {"message": "Auth service is running"}


@app.get("/health", tags=["health"])
async def health() -> dict:
    db_ok = False

    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False

    status_value = "ok" if db_ok else "degraded"
    return {"status": status_value, "db": "up" if db_ok else "down"}
