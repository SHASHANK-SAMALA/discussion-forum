"""Auth-service router package."""

from app.routers.admin_router import router as admin_router
from app.routers.auth_router import router as auth_router
from app.routers.user_router import router as user_router

__all__ = ["auth_router", "user_router", "admin_router"]
