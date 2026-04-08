# Forum Service

## Project Overview

Forum Service is the content domain layer for the Discussion Forum backend. It handles posts, comments, votes, media uploads, and search so user-generated discussion data stays isolated from authentication and notification concerns.

This service is backend-only and follows a modular, service/repository architecture with async PostgreSQL access and Redis event publishing.

---

## Project Structure

- `app/main.py` - FastAPI entrypoint, middleware, health, router wiring
- `app/modules/posts/` - post models, schemas, router, service, repository
- `app/modules/comments/` - comment models, schemas, router, service, repository
- `app/modules/votes/` - vote router, service, repository, schemas
- `app/modules/search/` - search router, service, strategy logic
- `app/modules/media/` - media upload router and storage service
- `app/shared/` - permission checks, audit logging, seeding, factories
- `app/core/` - DB setup, auth dependencies, Redis, events, logging, exceptions
- `alembic/` - schema migration versions
- `alembic.ini` - migration config
- `uploads/` - local media storage path

---

## Core Features

### 1) Post Management

**What:**

- Create, read, update, and soft-delete posts
- Support both numeric `id` and `thread_id` references
- Support feed sorting and pagination

**Why:**

- Posts are the root content unit for all discussions and downstream events.

**How:**

- Post router delegates to `PostService`
- Service uses repository queries for persistence and enrichment
- Soft-delete flags preserve moderation/audit continuity

### 2) Comment and Threaded Reply Management

**What:**

- Create top-level comments and nested replies
- Update and soft-delete comments
- Fetch comments by post reference

**Why:**

- Threaded discussions need structured reply chains and moderation-safe deletes.

**How:**

- Comment service validates post/parent relationships
- Repository enforces comment persistence and filtering
- Router publishes comment events after successful writes

### 3) Voting and Upvoter Retrieval

**What:**

- Cast/update post and comment votes
- Read upvoter lists for a target

**Why:**

- Voting drives ranking, engagement signals, and notification triggers.

**How:**

- Vote service/repository records vote deltas
- Router emits `vote_update` events
- Upvoter fetch combines vote rows with public user lookup data

### 4) Search and Feed Ranking

**What:**

- Search posts through dedicated search endpoints
- Support `latest`, `popular`, `trending`, and `top` feed modes

**Why:**

- Discovery quality depends on ranking strategy, not only creation time.

**How:**

- Search module applies strategy-based query behavior
- Repository builds ranking queries with vote/comment aggregates
- Service enriches response with tags, counts, and upvoter metadata

### 5) Media Uploads and Content Sanitization

**What:**

- Upload image/video assets
- Sanitize user-generated post/comment content

**Why:**

- Media support improves UX, and sanitization protects rendering safety.

**How:**

- Media router delegates storage to media service
- Sanitizer applies server-side cleaning before persistence
- Uploaded paths are returned for content embedding

### 6) Event Publishing for Realtime and Notifications

**What:**

- Publish domain events for posts/comments/votes/notifications

**Why:**

- Decouples write path from notification and websocket side effects.

**How:**

- `app/core/events.py` publishes to Redis stream `forum:events`
- Events include `type`, payload data, user context, and request correlation id

---

## Architecture Overview

High-level flow:

- HTTP request enters FastAPI router
- Router validates payload and dependencies (auth + DB)
- Service layer applies business rules and permissions
- Repository layer executes SQLAlchemy queries
- Router publishes Redis stream events when needed
- Enriched response is returned

Key architecture decisions:

- Module-first layout (`posts/comments/votes/search/media`) for clean boundaries
- Service/repository split to isolate business logic from query logic
- Redis stream event fan-out for asynchronous consumers
- Soft-delete model for moderation-safe lifecycle management

---

## Design Patterns Used

1. **Repository Pattern**
   - Encapsulates data access in module-specific repositories.

2. **Service Layer Pattern**
   - Centralizes domain logic, validation, and permission checks.

3. **Strategy Pattern (Search)**
   - Search behavior is selected through strategy classes.

4. **Factory Pattern (Service Wiring)**
   - `service_factory.py` builds service instances and shared dependencies.

---

## Database Design

Main tables (by domain):

- Posts domain: `posts`, `post_tags`
- Comments domain: `comments`
- Votes domain: `votes`
- Search/tag domain: `tags`
- Audit domain: `audit_logs`

Core constraints and behaviors:

- Soft-delete markers on posts/comments
- Aggregation-based ranking for feed sorting
- Parent-child consistency for threaded comments
- Audit logging for mutation events
- Alembic migrations for schema control

---

## Performance Highlights

- Batch enrichment reduces N+1 query patterns for post lists
- Ranked feed queries use SQL-level aggregation for efficient sorting
- Redis event publishing keeps write requests non-blocking for downstream workflows

Performance techniques:

- Async SQLAlchemy sessions
- Batched vote/comment/tag/upvoter enrichment
- Query helpers for soft-delete filtering
- Small event payloads for stream processing

---

## API Endpoints

| Method | Endpoint | Description |
|-------|----------|-------------|
| POST | `/forum/posts` | Create post |
| GET | `/forum/posts` | List posts with pagination/sort |
| GET | `/forum/posts/user/{username}` | List posts by author |
| GET | `/forum/posts/{post_ref}` | Get post by `id` or `thread_id` |
| PUT | `/forum/posts/{post_ref}` | Update post |
| DELETE | `/forum/posts/{post_ref}` | Soft-delete post |
| POST | `/forum/posts/{post_ref}/comments` | Create comment under post |
| POST | `/forum/comments` | Create top-level comment |
| GET | `/forum/comments/post/{post_ref}` | List comments for post |
| PUT | `/forum/comments/{comment_id}` | Update comment |
| DELETE | `/forum/comments/{comment_id}` | Soft-delete comment |
| POST | `/forum/votes` | Cast/update vote |
| GET | `/forum/votes/{target_type}/{target_id}/upvoters` | List upvoters |
| GET | `/forum/search` | Search posts |
| POST | `/media/upload` | Upload media file |
| GET | `/forum/health` | Service health |

---

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `DATABASE_URL` | ✅ | PostgreSQL connection string |
| `AUTH_SERVICE_URL` | ✅ | Auth-service base URL for user lookups |
| `REDIS_URL` | ✅ | Redis URL for event publishing |
| `SECRET_KEY` | ✅ | JWT validation key |
| `INTERNAL_SERVICE_KEY` | ✅ | Shared service-to-service key |
| `UPLOAD_DIR` | ❌ | Upload directory (default `uploads`) |
| `MAX_IMAGE_MB` | ❌ | Image upload limit |
| `MAX_VIDEO_MB` | ❌ | Video upload limit |
| `LOG_LEVEL` | ❌ | Logging verbosity |
| `ENVIRONMENT` | ❌ | Runtime environment label |

---

## How to Run

### Requirements

- Python 3.12+
- PostgreSQL
- Redis

### Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install uv
uv sync --frozen
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8002
```

### Docker (project root)

```bash
docker compose up -d --build forum-service forum-db redis
```

---

## Forum Flow (Summary)

1. Client sends post/comment/vote request
2. Service validates permissions and input
3. Repository persists mutation in PostgreSQL
4. Router/service publishes event to `forum:events`
5. Notification and realtime consumers react asynchronously

---

## Engineering Focus

This service demonstrates:

- modular backend domain design in a microservice
- async service/repository architecture
- event-driven integration via Redis streams
- ranked feed/search query design
- soft-delete and audit-aware content lifecycle handling

---

## Why This Service Matters

This service is the core discussion engine. Without it, there is no post/comment/vote workflow, no searchable forum content, and no domain events for notifications/realtime updates.
