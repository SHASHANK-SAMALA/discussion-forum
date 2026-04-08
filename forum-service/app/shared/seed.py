
"""Seed helpers for forum-service demo data.

The module populates posts, comments, and tags so the forum has realistic
content when it starts without existing user data.
"""

import asyncio
import random

from faker import Faker
from sqlalchemy import select

from app.core.database import AsyncSessionFactory
from app.core.http_client import HttpClientSingleton
from app.core.logger import get_logger
from app.modules.comments.models import Comment
from app.modules.posts.models import Post, PostTag
from app.modules.search.models import Tag
from app.modules.votes.models import Vote  # noqa: F401

fake = Faker()
logger = get_logger()

NUM_POSTS = 20
MAX_COMMENTS_PER_POST = 15
MAX_DEPTH = 3


async def _reconcile_existing_authors(db, real_users: list[dict]) -> None:
    """Reassign existing demo rows to real users when usernames still exist."""
    if not real_users:
        return

    username_to_user = {
        str(user["username"]): {"id": int(user["id"]), "username": str(user["username"])}
        for user in real_users
        if user.get("id") and user.get("username")
    }
    known_usernames = set(username_to_user.keys())

    posts_result = await db.execute(select(Post))
    comments_result = await db.execute(select(Comment))

    posts = list(posts_result.scalars().all())
    comments = list(comments_result.scalars().all())

    remapped_posts = 0
    remapped_comments = 0

    for post in posts:
        mapped = username_to_user.get(str(post.author_name))
        if mapped and int(post.author_id) == mapped["id"]:
            continue

        if mapped is None and str(post.author_name) in known_usernames:
            continue

        replacement = random.choice(real_users)
        post.author_id = int(replacement["id"])
        post.author_name = str(replacement["username"])
        remapped_posts += 1

    for comment in comments:
        mapped = username_to_user.get(str(comment.author_name))
        if mapped and int(comment.author_id) == mapped["id"]:
            continue

        if mapped is None and str(comment.author_name) in known_usernames:
            continue

        replacement = random.choice(real_users)
        comment.author_id = int(replacement["id"])
        comment.author_name = str(replacement["username"])
        remapped_comments += 1

    if remapped_posts or remapped_comments:
        logger.info(
            "Reconciled orphan authors",
            extra={"posts": remapped_posts, "comments": remapped_comments},
        )


async def _fetch_real_users() -> list[dict]:
    """Fetch active users from auth-service for seeding and reconciliation."""
    client = HttpClientSingleton.get_client()
    candidate_ids = ','.join(str(i) for i in range(1, 151))

    # Prefer internal batch endpoint (includes role and is_active); fallback to public endpoint.
    try:
        response = await client.get('/auth/users/batch', params={'ids': candidate_ids})
        if response.status_code == 200:
            users = response.json() or []
            active_users = [u for u in users if u.get('id') and u.get('username') and u.get('is_active', True)]
            if active_users:
                return active_users
    except Exception:
        pass

    try:
        response = await client.get('/auth/users/public-batch', params={'ids': candidate_ids})
        if response.status_code == 200:
            users = response.json() or []
            return [u for u in users if u.get('id') and u.get('username')]
    except Exception:
        pass

    return []


async def seed():
    """Populate the database with demo posts, tags, and threaded comments."""
    async with AsyncSessionFactory() as db:
        logger.info('Seeding posts')
        real_users = await _fetch_real_users()
        if not real_users:
            raise RuntimeError('No real users found in auth-service. Seed or register users before forum seeding.')

        await _reconcile_existing_authors(db, real_users)

        tags_cache: dict[str, Tag] = {}

        existing_tags_result = await db.execute(select(Tag))
        for tag in existing_tags_result.scalars().all():
            tags_cache[tag.name] = tag

        for _ in range(NUM_POSTS):
            post_author = random.choice(real_users)
            post = Post(
                title=fake.sentence(nb_words=6),
                content=fake.paragraph(nb_sentences=5),
                author_id=int(post_author['id']),
                author_name=str(post_author['username']),
            )
            db.add(post)
            await db.flush()

            selected_tags: set[str] = set()
            for _ in range(random.randint(1, 4)):
                tag_name = fake.word().lower()
                if tag_name in selected_tags:
                    continue

                if tag_name not in tags_cache:
                    tag = Tag(name=tag_name)
                    db.add(tag)
                    await db.flush()
                    tags_cache[tag_name] = tag
                else:
                    tag = tags_cache[tag_name]

                db.add(PostTag(post_id=post.id, tag_id=tag.id))
                selected_tags.add(tag_name)

            for _ in range(random.randint(3, MAX_COMMENTS_PER_POST)):
                comment_author = random.choice(real_users)
                comment = Comment(
                    post_id=post.id,
                    content=fake.sentence(),
                    author_id=int(comment_author['id']),
                    author_name=str(comment_author['username']),
                    parent_id=None,
                )
                db.add(comment)
                await db.flush()
                await create_replies(db, post.id, comment.id, depth=1, users=real_users)

        await db.commit()
        logger.info('Seeding complete')


async def create_replies(db, post_id: int, parent_id: int, depth: int, users: list[dict]):
    """Recursively create reply comments up to the configured depth."""
    if depth > MAX_DEPTH:
        return

    for _ in range(random.randint(0, 3)):
        reply_author = random.choice(users)
        reply = Comment(
            post_id=post_id,
            content=fake.sentence(),
            author_id=int(reply_author['id']),
            author_name=str(reply_author['username']),
            parent_id=parent_id,
        )
        db.add(reply)
        await db.flush()
        await create_replies(db, post_id, reply.id, depth + 1, users)


if __name__ == '__main__':
    """Run the forum seeding routine when executed as a script."""
    asyncio.run(seed())
