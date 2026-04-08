# Notification Service

## Project Overview

Notification Service is the asynchronous delivery layer for user notifications. It consumes forum events, stores notification inbox state, and pushes realtime updates through websockets.

This service keeps notification processing separate from forum write requests so content mutations stay fast while delivery logic runs independently.

---

## Project Structure

- `app/main.py` - FastAPI entrypoint, lifecycle startup, consumer bootstrapping
- `app/api/notifications.py` - HTTP routes for listing/marking notifications
- `app/consumers/notification_consumer.py` - Redis stream consumer loop
- `app/services/notification_service.py` - event processing and dispatch logic
- `app/repositories/notification_repository.py` - notification DB operations
- `app/models/notification.py` - SQLAlchemy notification model
- `app/schemas/notification.py` - API response/request schemas
- `app/ws/handler.py` - websocket endpoint
- `app/ws/manager.py` - websocket connection registry and send logic
- `app/core/` - DB/Redis/logger/middleware/exception utilities

---

## Core Features

### 1) Redis Stream Event Consumption

**What:**

- Consume messages from `forum:events`
- Acknowledge successful messages
- Retry and dead-letter failed messages

**Why:**

- Notification processing must be reliable and decoupled from forum request latency.

**How:**

- Consumer group reads stream batches
- Each message is decoded and passed to service layer
- Failed messages move to `forum:events:dead-letter` after retry threshold

### 2) Notification Persistence

**What:**

- Persist targeted notifications in PostgreSQL
- Track read/unread status per user

**Why:**

- Users need durable inbox state, not websocket-only ephemeral messages.

**How:**

- `NotificationService` creates notification records for `notification` event types
- Repository exposes create/list/mark-read/mark-all-read operations

### 3) Realtime WebSocket Delivery

**What:**

- Push targeted messages to authenticated user sockets
- Broadcast forum event updates to connected clients

**Why:**

- Clients should update UI immediately without polling-only behavior.

**How:**

- Websocket handler resolves user id from token
- Connection manager stores user->socket mappings
- Service sends JSON payloads to specific users or broadcast channels

### 4) Notification Inbox APIs

**What:**

- List unread notifications
- Mark one notification as read
- Mark all notifications as read

**Why:**

- UI needs explicit read-model endpoints for bell/panel state consistency.

**How:**

- APIs accept bearer header or query token
- User id is extracted from JWT
- Repository mutates only rows owned by that user

### 5) Graceful Degradation and Observability

**What:**

- Health checks for DB and Redis
- Structured logs with event metadata and request correlation

**Why:**

- Operators need quick diagnosis for delivery failures and dependency issues.

**How:**

- `/health` verifies both dependencies
- Consumer and websocket actions emit structured logs
- Errors are retried or isolated to dead-letter stream

---

## Architecture Overview

High-level flow:

- Forum service publishes domain event to Redis stream
- Notification consumer reads and decodes message
- Notification service persists data when event is user-targeted
- Connection manager pushes websocket payload to active clients
- Frontend reads inbox APIs for durable unread state

Key architecture decisions:

- Consumer group for controlled stream processing
- Separate persistence and websocket concerns in service + manager layers
- Token-based user resolution shared across HTTP and WS channels
- Dead-letter handling to prevent poison-message stalls

---

## Design Patterns Used

1. **Repository Pattern**
   - Notification persistence logic is isolated in `notification_repository.py`.

2. **Service Layer Pattern**
   - Event interpretation and dispatch rules live in `notification_service.py`.

3. **Consumer Worker Pattern**
   - Dedicated stream worker continuously processes event messages.

4. **Connection Manager Pattern**
   - Websocket connection lifecycle is centralized in `ws/manager.py`.

---

## Database Design

Main tables:

- `notifications`

Core constraints and behaviors:

- Notifications are scoped by `user_id`
- Read/unread state is mutable per row
- Payload JSON stores event context for UI navigation
- Timestamps support ordered unread retrieval

---

## Performance Highlights

- Stream consumption decouples notification cost from forum API response time
- Targeted websocket sends reduce unnecessary client traffic
- Unread-list queries are lightweight and ordered by creation time

Performance techniques:

- Async DB sessions
- Batched stream reads with ack-on-success
- Dead-socket cleanup during send failures
- Limited retry count before dead-lettering

---

## API Endpoints

| Method | Endpoint | Description |
|-------|----------|-------------|
| GET | `/notifications` | List unread notifications for current user |
| POST | `/notifications/mark-all-read` | Mark all notifications read |
| POST | `/notifications/mark-read` | Mark one notification read |
| WS | `/ws?token=...` | Connect realtime notification channel |
| GET | `/health` | Service health check |

---

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `DATABASE_URL` | ✅ | PostgreSQL connection string |
| `REDIS_URL` | ✅ | Redis stream connection URL |
| `JWT_SECRET` | ✅ | JWT verification key (must match auth secret) |
| `APP_ENV` | ❌ | Runtime environment label |
| `LOG_LEVEL` | ❌ | Logging verbosity |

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
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8003
```

### Docker (project root)

```bash
docker compose up -d --build notification-service notif-db redis
```

---

## Notification Flow (Summary)

1. Forum publishes event to `forum:events`
2. Consumer reads and decodes stream message
3. Service persists user-targeted notification rows
4. Websocket manager sends realtime payloads
5. UI consumes `/notifications` APIs for unread state

---

## Engineering Focus

This service demonstrates:

- asynchronous event-driven processing with Redis streams
- durable notification inbox design
- websocket connection lifecycle management
- safe retry/dead-letter handling for failed messages
- clean boundaries between consumer, service, repository, and transport layers

---

## Why This Service Matters

This service ensures users receive timely, durable notifications without coupling delivery cost to forum write requests. Without it, notification bell state and realtime delivery workflows break.
