# Low-Level Design — Discussion Forum Platform

> **Stack:** Python (FastAPI) · PostgreSQL · Redis Streams · React + Vite + Zustand · NGINX

---

## Architecture Overview

The system is split into **3 independent backend microservices** sitting behind an NGINX API Gateway, with a React frontend communicating via REST and WebSocket.

```
Browser
  │
  ├── REST_API ──► API Gateway (NGINX · localhost:80)
  └── WS_Upgrade ─┘
                   │
          ┌────────┼────────────────┐
          ▼        ▼                ▼
    Auth Svc   Forum Svc      Notification Svc
    :8001      :8002              :8003
      │           │  publish          │  subscribe
      ▼           ▼                  ▼
   Auth DB    Forum DB ──► Redis Streams ◄──┘
                                           │
                                      Notification DB
```

Forum Service also calls Auth Service internally (via `httpx` + X-Service-Key) for user enrichment.

---

## Part 1 — Database Schema

Note: Because each service owns a separate database, cross-service user links are stored as logical references (matching user IDs), not SQL-enforced foreign keys across databases.

### Auth Service DB

**USERS**
| Column | Type | Constraint |
|---|---|---|
| id | uuid | PK |
| email | string | |
| username | string | |
| hashed_password | string | |
| name | string | |
| avatar_url | string | |
| bio | string | |
| role | string | |
| is_deleted | bool | |
| deleted_at | timestamp | |
| created_at | timestamp | |

**REFRESH_TOKENS**
| Column | Type | Constraint |
|---|---|---|
| id | uuid | PK |
| user_id | uuid | FK → USERS |
| token | string | |
| expires_at | timestamp | |
| created_at | timestamp | |

---

### Forum Service DB

**POSTS**
| Column | Type | Constraint |
|---|---|---|
| id | uuid | PK |
| thread_id | string | |
| author_id | uuid | Logical ref → Auth USERS.id (no cross-DB FK) |
| title | string | |
| content | text | |
| tags | string[] | |
| is_deleted | bool | |
| deleted_at | timestamp | |
| created_at | timestamp | |
| updated_at | timestamp | |

**COMMENTS**
| Column | Type | Constraint |
|---|---|---|
| id | uuid | PK |
| post_id | uuid | FK → POSTS |
| parent_id | uuid | FK → COMMENTS (self-ref for nested replies) |
| author_id | uuid | Logical ref → Auth USERS.id (no cross-DB FK) |
| content | text | |
| is_deleted | bool | |
| created_at | timestamp | |
| updated_at | timestamp | |

**VOTES**
| Column | Type | Constraint |
|---|---|---|
| id | uuid | PK |
| voter_id | uuid | Logical ref → Auth USERS.id (no cross-DB FK) |
| target_type | string | `"post"` or `"comment"` |
| target_id | uuid | |
| value | int | `+1` |
| created_at | timestamp | |

---

### Notification Service DB

**NOTIFICATIONS**
| Column | Type | Constraint |
|---|---|---|
| id | uuid | PK |
| user_id | uuid | Logical ref → Auth USERS.id (no cross-DB FK) |
| kind | string | e.g. `reply`, `mention`, `new_post` |
| message | string | |
| actor_id | uuid | |
| actor_name | string | |
| post_id | uuid | |
| comment_id | uuid | |
| payload_json | json | |
| read | bool | |
| created_at | timestamp | |

---

## Part 2 — Internal Module Structure

### Auth Service (port 8001)
```
auth-service/
├── routers/        auth, user, admin
├── services/       auth, token, permission
├── repositories/   user_repo, token_repo
├── models/         SQLAlchemy ORM
├── schemas/        Pydantic
└── core/           security, deps, logger, db
```

### Forum Service (port 8002)
```
forum-service/
├── posts/          router, service, repo, model
├── comments/       nested comments, soft delete
├── votes/          upvote, target types
├── search/         full-text, tags, filters
├── media/          upload, static serve
├── core/           db, auth, redis, events
└── shared/         permissions, sanitizer, audit
```

### Notification Service (port 8003)
```
notification-service/
├── ws_manager/     connection registry, broadcast
├── redis_consumer/ xreadgroup, ack, dead-letter
├── notif_service/  persist, mark-read
├── repository/     notif DB reads/writes
└── core/           local JWT, logger, db
```

### Frontend (React + Vite + Zustand)
```
frontend/
├── pages/          Home, Post, Search, Profile,
│                   Login, Register, Admin/Mod/Member dash, CreatePost
├── api/            auth.api.js, forum.api.js, notification.api.js
│                   (axios + retry queue)
├── stores/         auth.store.js, notification.store.js, ui.store.js
└── ws/             socket.js, useSocket.js
                    (reconnect backoff, token as query param, forum_event dispatch)
```

---

## Part 3 — API Contract

### Auth Service — port 8001

| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| POST | `/auth/register` | public | Register new user, hash password |
| POST | `/auth/login` | public | Returns JWT + sets HttpOnly refresh cookie |
| POST | `/auth/refresh` | cookie | Validate refresh token, return new access token |
| POST | `/auth/logout` | JWT | Delete refresh token from DB, clear cookie |
| POST | `/auth/change-password` | JWT | Change password after verifying old one |
| GET | `/auth/me` | JWT | Return current user profile |
| PATCH | `/auth/me` | JWT | Update name, avatar, bio |
| DELETE | `/auth/me` | JWT | Soft-delete account |
| GET | `/auth/users/suggest` | JWT | Mention autocomplete — @username lookup |
| GET | `/auth/users/public-batch` | public | Bulk fetch avatars/names for post cards |
| GET | `/auth/internal/users/lookup` | service key | Forum-service user enrichment |
| GET | `/auth/users/by-id/{id}` | service key | Internal user fetch by ID |
| GET | `/auth/users/batch` | service key | Internal bulk user fetch |
| PATCH | `/auth/users/{id}/role` | admin | Promote / demote user role |
| GET | `/auth/users` | admin | List all users with roles |

### Forum Service — port 8002

| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| POST | `/forum/posts` | JWT | Create post; publishes `new_post` event to Redis |
| GET | `/forum/posts` | public | Paginated feed — sort: latest/popular/trending/top |
| GET | `/forum/posts/{ref}` | public | Get single post with counts and tags |
| PUT | `/forum/posts/{ref}` | JWT | Edit post — owner or mod/admin only |
| DELETE | `/forum/posts/{ref}` | JWT | Soft-delete — owner or mod/admin only |
| GET | `/forum/posts/user/{username}` | public | All posts by a given user |
| POST | `/forum/comments` | JWT | Add comment or nested reply; publishes `new_comment` event |
| GET | `/forum/comments/post/{ref}` | public | Get threaded comments for a post |
| PUT | `/forum/comments/{id}` | JWT | Edit comment — owner or mod/admin |
| DELETE | `/forum/comments/{id}` | JWT | Soft-delete comment |
| POST | `/forum/votes` | JWT | Upvote post or comment; publishes `vote_update` event |
| GET | `/forum/votes/{type}/{id}/upvoters` | public | List users who voted on target |
| GET | `/forum/search` | public | Full-text search by keyword, tag, sort |
| POST | `/media/upload` | JWT | Upload image/video for post or avatar |

### Notification Service — port 8003

| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| WS | `/ws?token=...` | JWT query | Open WebSocket; token validated locally on connect |
| GET | `/notifications` | JWT | List notifications for current user |
| POST | `/notifications/mark-read` | JWT | Mark one notification as read |
| POST | `/notifications/mark-all-read` | JWT | Mark all notifications as read |
| GET | `/health` | public | Check DB + Redis connectivity |

---

## Part 4 — Key Sequence Flows

### Flow 1 — User Login + Session Restore

```
Browser → NGINX               POST /auth/login (email + password)
NGINX   → Auth Svc            Forward to auth-service:8001
Auth Svc → Auth DB            Lookup user, verify bcrypt hash
Auth Svc → Auth DB            Write refresh_token row with expiry
Auth Svc → Browser            Return signed JWT + set HttpOnly cookie
Browser → Notif Svc           Open WebSocket /ws?token=JWT
                              Token validated locally by notification-service
                              Connection registered in WS Manager (keyed by user_id)
```

### Flow 2 — Create Post (Realtime Broadcast to All Users)

```
Browser  → Forum Svc          POST /forum/posts (title, content, tags, Bearer JWT)
Forum Svc → local             deps.py decodes JWT locally — extracts user_id, role, username
                              ⚡ No auth-service call needed
Forum Svc → Forum DB          INSERT post row (author_id, sanitized content, tags, thread_id)
Forum Svc → Redis             XADD forum:events → {type: new_post, post_id, author_id, title}
Notif Svc → Redis             XREADGROUP reads new entry
Notif Svc → Redis             XACK — marks entry as processed
Notif Svc → All WS clients    Broadcast forum_event to every connected browser
Browser  → Forum Svc          forum_event received → HomePage re-fetches GET /forum/posts
```

### Flow 3 — Comment Reply → Targeted Notification

```
User B   → Forum Svc          POST /forum/comments (reply to User A's post)
Forum Svc → Forum DB          INSERT comment row (post_id, parent_id, author_id)
Forum Svc → Auth Svc          GET /auth/internal/users/lookup (X-Service-Key) → fetch User A details
Forum Svc → Redis             XADD forum:events → {type: notify_user, target: User A, message: "...replied"}
Notif Svc → Redis             XREADGROUP reads event (user-targeted)
Notif Svc → Notif DB          INSERT notification row for User A (kind, message, actor_id, read=false)
Notif Svc → User A WS         Push targeted WS message to User A's connection only
Browser A → local             notification.store.js increments bell count → unread badge shown
```

### Flow 4 — @mention in a Comment

```
Browser  → Forum Svc          POST /forum/comments (content contains "@username")
Forum Svc → local             mentionParser extracts @usernames from sanitized content
Forum Svc → Auth Svc          GET /auth/users/suggest → resolve usernames to user_ids
Forum Svc → Redis             XADD one notify_user event per mentioned user
Notif Svc → Notif DB + WS     Persist notification + push to each mentioned user's open connection
```

---

## Part 5 — Role Permission Matrix

| Action | Member | Moderator | Admin |
|---|:---:|:---:|:---:|
| **Posts & Comments** | | | |
| Create a post | ✅ | ✅ | ✅ |
| Edit own post | ✅ | ✅ | ✅ |
| Delete own post | ✅ | ✅ | ✅ |
| Edit any post | ❌ | ✅ | ✅ |
| Delete any post | ❌ | ✅ | ✅ |
| Write a comment / reply | ✅ | ✅ | ✅ |
| Edit own comment | ✅ | ✅ | ✅ |
| Delete any comment | ❌ | ✅ | ✅ |
| **Votes & Media** | | | |
| Vote on post or comment | ✅ | ✅ | ✅ |
| Upload media / avatar | ✅ | ✅ | ✅ |
| **User Management** | | | |
| View own profile, edit bio/avatar | ✅ | ✅ | ✅ |
| View user list | ❌ | ❌ | ✅ |
| Promote / demote user role | ❌ | ❌ | ✅ |
| Soft-delete user account | ❌ | ❌ | ✅ |
| **Notifications** | | | |
| Receive reply notifications | ✅ | ✅ | ✅ |
| Receive @mention notifications | ✅ | ✅ | ✅ |
| Receive realtime forum events via WS | ✅ | ✅ | ✅ |
| **Dashboards** | | | |
| Member dashboard | ✅ | ✅ | ✅ |
| Moderator dashboard | ❌ | ✅ | ✅ |
| Admin dashboard | ❌ | ❌ | ✅ |

---

## Design Decisions Worth Discussing

| Decision | Rationale |
|---|---|
| JWT decoded locally in Forum Service | Avoids a synchronous hop to Auth Service on every request — reduces latency and decouples services |
| Redis Streams (`XADD` / `XREADGROUP`) over pub/sub | Consumer groups with `XACK` give at-least-once delivery and dead-letter handling — pub/sub would drop messages for offline consumers |
| Soft-delete everywhere | Preserves data integrity for audit, moderation review, and potential restore — hard deletes break FK chains |
| HttpOnly refresh token cookie | Not accessible to JavaScript — prevents XSS token theft |
| Notification Service holds local JWT validation | Avoids Auth Service dependency on every WS connect; keeps the WS handshake fast |
| `parent_id` self-reference on COMMENTS | Enables infinitely nested replies with a single table |
