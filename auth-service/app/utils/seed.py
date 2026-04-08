
"""Seed helpers for auth-service demo accounts."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.security import hash_password
from app.models.user import User


async def seed_default_admin(session: AsyncSession) -> None:
    result = await session.execute(select(User).where(User.email == settings.admin_email))
    existing = result.scalar_one_or_none()
    if existing:
        return

    admin_user = User(
        email=settings.admin_email,
        username=settings.admin_username,
        hashed_password=hash_password(settings.admin_password),
        role="admin",
        is_active=True,
    )
    session.add(admin_user)
    await session.commit()


async def seed_default_users(session: AsyncSession) -> None:
    default_users = [
        {"email": "moderator@example.com", "username": "moderator", "password": "moderator123", "role": "moderator"},
        {"email": "member1@example.com", "username": "member1", "password": "member123", "role": "member"},
        {"email": "member2@example.com", "username": "member2", "password": "member123", "role": "member"},
        {"email": "member3@example.com", "username": "member3", "password": "member123", "role": "member"},
    ]

    for user_data in default_users:
        by_email = await session.execute(select(User).where(User.email == user_data["email"]))
        existing_email = by_email.scalar_one_or_none()
        if existing_email:
            continue

        by_username = await session.execute(select(User).where(User.username == user_data["username"]))
        existing_username = by_username.scalar_one_or_none()
        if existing_username:
            continue

        user = User(
            email=user_data["email"],
            username=user_data["username"],
            hashed_password=hash_password(user_data["password"]),
            role=user_data["role"],
            is_active=True,
        )
        session.add(user)

    await session.commit()
