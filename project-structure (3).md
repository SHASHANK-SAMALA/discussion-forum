# Discussion Forum — Simplified Production-Ready Project Structure

> FastAPI microservices · PostgreSQL (3 isolated instances) · Redis · WebSocket · React · Nginx · Docker

---

## Root Layout

```
discussion-forum/
├── docker-compose.yml                  # orchestrates all 8 containers
├── docker-compose.override.yml         # local dev overrides (hot reload)
├── .env.example                        # template — commit this, not .env
├── .gitignore
├── README.md
│
├── nginx/                              # reverse proxy — single entry point
├── auth-service/                       # users, roles, JWT
├── forum-service/                      # posts, comments, votes, search
├── notification-service/               # notifications + WebSocket
└── frontend/                           # React SPA
```

---

## 1. nginx/

> Sits in front of everything. The only thing the internet talks to.
> Routes auth, forum, websocket, and frontend directly.

```
nginx/
├── Dockerfile
├── nginx.conf                          # main config
└── conf.d/
    └── default.conf                    # upstream definitions + routing rules
```

**nginx/nginx.conf** — worker config, gzip, security headers

**nginx/conf.d/default.conf** — upstream blocks:
```
upstream auth_service      { server auth-service:8001; }
upstream forum_service     { server forum-service:8002; }
upstream notification_ws   { server notification-service:8003; }
upstream frontend          { server frontend:3000; }

/auth/*    → auth_service      (REST)
/forum/*   → forum_service     (REST)
/ws        → notification_ws   (WebSocket upgrade)
/          → frontend          (React app)
```

---

## 2. auth-service/

> Owns: users, roles, JWT, sessions, profile management.
> Database: `auth_db` on port `5433`.

```
auth-service/
├── Dockerfile
├── requirements.txt
├── .env
├── .env.example
├── alembic.ini                         # DB migration config
│
├── alembic/
│   ├── env.py
│   └── versions/                       # one file per migration
│       ├── 001_create_users.py
│       ├── 002_create_refresh_tokens.py
│       ├── 003_add_profile_and_password_reset.py
│       ├── 004_add_soft_delete_columns.py
│       └── 005_drop_password_reset_tokens.py
│
└── app/
    ├── main.py                         # FastAPI app, lifespan startup
    ├── config.py                       # pydantic Settings
    │
    ├── core/
    │   ├── __init__.py
    │   ├── database.py                 # Singleton: SQLAlchemy async engine
    │   ├── dependencies.py             # FastAPI Depends() — get_db, get_current_user
    │   ├── exceptions.py               # custom exception classes
    │   └── security.py                 # bcrypt hashing, JWT encode/decode
    │
    ├── models/
    │   ├── __init__.py
    │   ├── user.py                     # User model (role as string: admin/moderator/member)
    │   └── refresh_token.py            # RefreshToken model
    │
    ├── schemas/
    │   ├── __init__.py
    │   ├── user.py                     # UserCreate, UserResponse, UserUpdate
    │   ├── auth.py                     # LoginRequest, TokenResponse
    │   └── role.py                     # RoleResponse
    │
    ├── repositories/
    │   ├── __init__.py
    │   ├── interfaces.py               # AbstractUserRepository (DIP)
    │   ├── user_repository.py          # PostgresUserRepository implements interface
    │   └── token_repository.py         # RefreshToken DB operations
    │
    ├── services/
    │   ├── __init__.py
    │   ├── auth_service.py             # register, login, refresh, logout
    │   ├── token_factory.py            # Factory: access / refresh tokens
    │   └── permission_service.py       # Strategy: Admin / Moderator / Member rules
    │
    ├── routers/
    │   ├── __init__.py
    │   ├── auth_router.py              # /auth/register, /login, /refresh, /logout
    │   ├── user_router.py              # /auth/me and user lookup/admin profile routes
    │   └── admin_router.py             # /auth/users/{id}/role — admin only
    │
    └── utils/
        ├── __init__.py
      └── seed.py                     # seeds default admin user on startup (from .env)
```

**Design patterns inside auth-service:**
- `database.py` → **Singleton** (one engine, one session factory)
- `token_factory.py` → **Factory** (creates the right token type)
- `permission_service.py` → **Strategy** (per-role permission rules)
- `repositories/interfaces.py` → **Repository + DIP** (abstract base, concrete postgres impl)

---

## 3. forum-service/

> Owns: posts, comments, votes, search, tags.
> Database: `forum_db` on port `5434`.
> Redis: used for Pub/Sub event delivery.

```
forum-service/
├── Dockerfile
├── requirements.txt
├── .env
├── .env.example
├── alembic.ini
│
├── alembic/
│   └── versions/
│       ├── 001_create_posts.py
│       ├── 002_create_comments.py
│       ├── 003_create_votes.py
│       ├── 004_create_tags.py
│       └── 005_create_post_tags.py
│
└── app/
    ├── main.py
    ├── config.py
    │
    ├── core/
    │   ├── __init__.py
    │   ├── database.py                 # Singleton: async SQLAlchemy engine
    │   ├── redis_client.py             # Singleton: Redis async connection — Pub/Sub in Phase 4, upgraded to Streams in Phase 7
    │   ├── http_client.py              # Singleton: HTTPX client → calls auth-service
    │   ├── dependencies.py             # get_db, get_current_user (via auth-service call)
    │   └── exceptions.py
    │
    ├── models/
    │   ├── __init__.py
    │   ├── post.py                     # Post model
    │   ├── comment.py                  # Comment model (self-referential parent_id)
    │   ├── vote.py                     # Vote model (target_type: post | comment)
    │   ├── tag.py                      # Tag model
    │   └── post_tag.py                 # PostTag junction
    │
    ├── schemas/
    │   ├── __init__.py
    │   ├── post.py                     # PostCreate, PostResponse, PostUpdate
    │   ├── comment.py                  # CommentCreate, CommentResponse (nested)
    │   ├── vote.py                     # VoteCreate, VoteResponse
    │   └── search.py                   # SearchQuery, SearchResult
    │
    ├── repositories/
    │   ├── __init__.py
    │   ├── interfaces.py               # AbstractPostRepo, AbstractCommentRepo, etc.
    │   ├── post_repository.py
    │   ├── comment_repository.py       # handles nested comment tree queries
    │   ├── vote_repository.py          # idempotent upsert logic
    │   └── search_repository.py        # PostgreSQL full-text search queries
    │
    ├── services/
    │   ├── __init__.py
    │   ├── post_service.py             # create, edit, delete, paginate
    │   ├── comment_service.py          # create, reply, soft-delete, build tree
    │   ├── vote_service.py             # cast, remove, count votes
    │   ├── search_service.py           # orchestrates search strategies
    │   └── permission_service.py       # Strategy: who can edit/delete what
    │
    ├── routers/
    │   ├── __init__.py
    │   ├── post_router.py              # GET/POST /posts, GET/PATCH/DELETE /posts/{id}
    │   ├── comment_router.py           # GET/POST /posts/{id}/comments, /comments/{id}/reply
    │   ├── vote_router.py              # POST/DELETE /votes
    │   └── search_router.py            # GET /search
    │
    └── search/
        ├── __init__.py
        ├── strategies/
        │   ├── __init__.py
        │   ├── base.py                 # AbstractSearchStrategy (OCP + DIP)
        │   ├── keyword_strategy.py     # full-text keyword search
        │   ├── tag_strategy.py         # filter by tag
        │   └── date_strategy.py        # filter by date range
        └── search_context.py           # Strategy context — picks the right strategy
```

**Design patterns inside forum-service:**
- `database.py` → **Singleton**
- `search/strategies/` → **Strategy** (swap search algorithm without touching router)
- `repositories/interfaces.py` → **Repository + DIP**
- `permission_service.py` → **Strategy** (Member / Moderator / Admin rules)

---

## 4. notification-service/

> Owns: notifications, preferences, and live WebSocket delivery.
> Database: `notif_db` on port `5435`.
> Redis: subscribes to Pub/Sub events.

```
notification-service/
├── Dockerfile
├── requirements.txt
├── .env
├── .env.example
├── alembic.ini
│
├── alembic/
│   └── versions/
│       ├── 001_create_notifications.py
│       └── 002_create_preferences.py
│
└── app/
    ├── main.py                         # starts WS manager on lifespan
    ├── config.py
    │
    ├── core/
    │   ├── __init__.py
    │   ├── database.py                 # Singleton: async engine
    │   ├── http_client.py              # Singleton: HTTPX client → verifies JWT via auth-service
    │   ├── redis_client.py             # Singleton: Redis async connection — Pub/Sub in Phase 4, upgraded to Streams in Phase 7
    │   ├── dependencies.py
    │   └── exceptions.py
    │
    ├── models/
    │   ├── __init__.py
    │   ├── notification.py             # Notification model
    │   └── preference.py               # NotificationPreference model
    │
    ├── schemas/
    │   ├── __init__.py
    │   ├── notification.py             # NotificationResponse
    │   └── preference.py               # PreferenceUpdate
    │
    ├── repositories/
    │   ├── __init__.py
    │   ├── interfaces.py
    │   ├── notification_repository.py
    │   └── preference_repository.py
    │
    ├── services/
    │   ├── __init__.py
    │   ├── notification_service.py     # create, mark read, list
    │   └── notification_factory.py     # Factory: ReplyNotif / MentionNotif / VoteNotif
    │
    ├── routers/
    │   ├── __init__.py
    │   ├── notification_router.py      # GET /notifications, PATCH /read, /read-all
    │   └── preference_router.py        # GET/PATCH /preferences
    │
    ├── workers/
    │   ├── __init__.py
    │   └── stream_consumer.py          # Redis listener — Phase 5 Pub/Sub, Phase 7 XREADGROUP
    │
    └── websocket/
        ├── __init__.py
        ├── manager.py                  # Singleton: {user_id: WebSocket} map
      └── router.py                   # WS /ws endpoint — JWT verify via http_client, connect, disconnect
```

**Design patterns inside notification-service:**
- `websocket/manager.py` → **Singleton** (one map of all live connections)
- `notification_factory.py` → **Factory** (right notification object per type)
- `repositories/interfaces.py` → **Repository + DIP**

---

## 5. frontend/

> React + JSX SPA.
> Talks to Nginx, which routes requests directly to auth/forum services.
> Opens WebSocket to Nginx → Notification Service.
> Styling: strict separate `.css` files only (no Bootstrap, no Tailwind).

```
frontend/
├── Dockerfile
├── nginx.conf                          # serves built React on port 3000
├── package.json
├── jsconfig.json
├── .env
├── .env.example
│
├── public/
│   └── index.html
│
└── src/
  ├── main.jsx                        # ReactDOM.render entry
  ├── App.jsx                         # routes, layout wrapper
  ├── styles/
  │   ├── global.css                  # app-wide base styles
  │   ├── variables.css               # shared CSS variables
  │   └── utilities.css               # shared utility classes
    │
    ├── api/                            # all HTTP calls — never fetch() in components
  │   ├── client.js                   # Axios instance with base URL + JWT interceptor
  │   ├── auth.api.js                 # register, login, me, logout
  │   ├── forum.api.js                # posts, comments, votes, search
  │   └── notification.api.js         # list, mark read
    │
    ├── socket/
  │   ├── socket.js                   # WebSocket client Singleton
  │   └── useSocket.js                # React hook — connects, exposes onMessage
    │
    ├── store/                          # Zustand global state (lightweight, no boilerplate)
  │   ├── auth.store.js               # user, token, isLoggedIn
  │   ├── notification.store.js       # notifications list, unread count
  │   └── ui.store.js                 # loading states, toasts
    │
    ├── hooks/                          # reusable React hooks
  │   ├── useAuth.js
  │   ├── usePosts.js
  │   ├── useComments.js
  │   └── useNotifications.js
    │
  ├── components/                     # pure, reusable UI — no business logic; each component has its own CSS file
    │   ├── ui/
  │   │   ├── Button.jsx
  │   │   ├── Button.css
  │   │   ├── Input.jsx
  │   │   ├── Input.css
  │   │   ├── Modal.jsx
  │   │   ├── Modal.css
  │   │   ├── Avatar.jsx
  │   │   ├── Avatar.css
  │   │   ├── Badge.jsx               # role badge: Admin / Moderator / Member
  │   │   ├── Badge.css
  │   │   ├── Spinner.jsx
  │   │   ├── Spinner.css
  │   │   ├── Toast.jsx
  │   │   ├── Toast.css
  │   │   ├── Pagination.jsx
  │   │   └── Pagination.css
    │   │
    │   ├── layout/
  │   │   ├── Navbar.jsx              # top bar: logo, search, notif bell, avatar
  │   │   ├── Navbar.css
  │   │   ├── Sidebar.jsx             # categories, tags filter
  │   │   ├── Sidebar.css
  │   │   ├── PageWrapper.jsx         # consistent page padding
  │   │   └── PageWrapper.css
    │   │
    │   ├── auth/
  │   │   ├── LoginForm.jsx
  │   │   ├── LoginForm.css
  │   │   ├── RegisterForm.jsx
  │   │   ├── RegisterForm.css
  │   │   └── ProtectedRoute.jsx      # redirects if not logged in
    │   │
    │   ├── posts/
  │   │   ├── PostCard.jsx            # title, author, vote count, tag pills
  │   │   ├── PostCard.css
  │   │   ├── PostList.jsx            # paginated list of PostCards
  │   │   ├── PostList.css
  │   │   ├── PostEditor.jsx          # create/edit post form (title, content, tags)
  │   │   ├── PostEditor.css
  │   │   ├── PostDetail.jsx          # full post + comment thread
  │   │   └── PostDetail.css
    │   │
    │   ├── comments/
  │   │   ├── CommentTree.jsx         # renders nested comment tree recursively
  │   │   ├── CommentTree.css
  │   │   ├── CommentCard.jsx         # single comment: author, content, vote, reply
  │   │   ├── CommentCard.css
  │   │   ├── CommentEditor.jsx       # reply form
  │   │   └── CommentEditor.css
    │   │
    │   ├── votes/
  │   │   ├── VoteButton.jsx          # up/down with optimistic update
  │   │   └── VoteButton.css
    │   │
    │   ├── notifications/
  │   │   ├── NotificationBell.jsx    # bell icon with unread count badge
  │   │   ├── NotificationBell.css
  │   │   ├── NotificationPanel.jsx   # dropdown list of notifications
  │   │   ├── NotificationPanel.css
  │   │   ├── NotificationItem.jsx    # single notification row
  │   │   └── NotificationItem.css
    │   │
    │   └── search/
  │       ├── SearchBar.jsx           # input with debounce
  │       ├── SearchBar.css
  │       ├── SearchResults.jsx       # results list with highlight
  │       └── SearchResults.css
    │
    ├── pages/                          # route-level components — compose from components/
  │   ├── HomePage.jsx                # post feed + sidebar
  │   ├── HomePage.css
  │   ├── PostPage.jsx                # single post + comments
  │   ├── PostPage.css
  │   ├── CreatePostPage.jsx
  │   ├── CreatePostPage.css
  │   ├── SearchPage.jsx
  │   ├── SearchPage.css
  │   ├── LoginPage.jsx
  │   ├── LoginPage.css
  │   ├── RegisterPage.jsx
  │   ├── RegisterPage.css
  │   ├── ProfilePage.jsx             # view / edit own profile
  │   └── ProfilePage.css
    │   │
    │   └── dashboards/
  │       ├── AdminDashboard.jsx      # manage users, promote/demote roles
  │       ├── AdminDashboard.css
  │       ├── ModeratorDashboard.jsx  # review flagged posts, delete any content
  │       ├── ModeratorDashboard.css
  │       ├── MemberDashboard.jsx     # own posts, notifications, activity
  │       └── MemberDashboard.css
    │
    └── utils/
    ├── formatDate.js
    ├── mentionParser.js            # detects @username in comment text
    └── constants.js                # API base URL, WS URL, roles enum
```

---

## 6. Root-level Docker Files

### docker-compose.yml

```yaml
services:
  # services intentionally unexposed — all traffic through nginx:80

  nginx:
    build: ./nginx
    ports:
      - "80:80"
    depends_on:
      - auth-service
      - forum-service
      - notification-service
      - frontend
    networks:
      - forum_network

  auth-service:
    build: ./auth-service
    env_file: ./auth-service/.env
    depends_on:
      auth-db:
        condition: service_healthy
    networks:
      - forum_network

  forum-service:
    build: ./forum-service
    env_file: ./forum-service/.env
    depends_on:
      forum-db:
        condition: service_healthy
      redis:
        condition: service_healthy
    networks:
      - forum_network

  notification-service:
    build: ./notification-service
    env_file: ./notification-service/.env
    depends_on:
      notif-db:
        condition: service_healthy
      auth-service:
        condition: service_started
      redis:
        condition: service_healthy
    networks:
      - forum_network

  frontend:
    build: ./frontend
    networks:
      - forum_network

  auth-db:
    image: postgres:15
    environment:
      POSTGRES_DB: auth_db
      POSTGRES_USER: auth_user
      POSTGRES_PASSWORD: auth_pass
    volumes:
      - auth_db_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U auth_user -d auth_db"]
      interval: 5s
      retries: 5
    networks:
      - forum_network

  forum-db:
    image: postgres:15
    environment:
      POSTGRES_DB: forum_db
      POSTGRES_USER: forum_user
      POSTGRES_PASSWORD: forum_pass
    volumes:
      - forum_db_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U forum_user -d forum_db"]
      interval: 5s
      retries: 5
    networks:
      - forum_network

  notif-db:
    image: postgres:15
    environment:
      POSTGRES_DB: notif_db
      POSTGRES_USER: notif_user
      POSTGRES_PASSWORD: notif_pass
    volumes:
      - notif_db_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U notif_user -d notif_db"]
      interval: 5s
      retries: 5
    networks:
      - forum_network

  redis:
    image: redis:7-alpine
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      retries: 5
    networks:
      - forum_network

volumes:
  auth_db_data:
  forum_db_data:
  notif_db_data:

networks:
  forum_network:
    driver: bridge
```

---

## 7. Complete Flat Tree (Every File)

```
discussion-forum/
│
├── docker-compose.yml
├── docker-compose.override.yml
├── .env.example
├── .gitignore
├── README.md
│
├── nginx/
│   ├── Dockerfile
│   ├── nginx.conf
│   └── conf.d/
│       └── default.conf
│
├── auth-service/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── .env
│   ├── .env.example
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/
│   │       ├── 001_create_users.py
│   │       ├── 002_create_refresh_tokens.py
│   │       ├── 003_add_profile_and_password_reset.py
│   │       ├── 004_add_soft_delete_columns.py
│   │       └── 005_drop_password_reset_tokens.py
│   └── app/
│       ├── main.py
│       ├── config.py
│       ├── core/
│       │   ├── __init__.py
│       │   ├── database.py
│       │   ├── dependencies.py
│       │   ├── exceptions.py
│       │   └── security.py
│       ├── models/
│       │   ├── __init__.py
│       │   ├── user.py
│       │   └── refresh_token.py
│       ├── schemas/
│       │   ├── __init__.py
│       │   ├── user.py
│       │   ├── auth.py
│       │   └── role.py
│       ├── repositories/
│       │   ├── __init__.py
│       │   ├── interfaces.py
│       │   ├── user_repository.py
│       │   └── token_repository.py
│       ├── services/
│       │   ├── __init__.py
│       │   ├── auth_service.py
│       │   ├── token_factory.py
│       │   └── permission_service.py
│       ├── routers/
│       │   ├── __init__.py
│       │   ├── auth_router.py
│       │   ├── user_router.py
│       │   └── admin_router.py
│       └── utils/
│           ├── __init__.py
│           └── seed.py
│
├── forum-service/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── .env
│   ├── .env.example
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/
│   │       ├── 001_create_posts.py
│   │       ├── 002_create_comments.py
│   │       ├── 003_create_votes.py
│   │       ├── 004_create_tags.py
│   │       └── 005_create_post_tags.py
│   └── app/
│       ├── main.py
│       ├── config.py
│       ├── core/
│       │   ├── __init__.py
│       │   ├── database.py
│       │   ├── redis_client.py
│       │   ├── http_client.py
│       │   ├── dependencies.py
│       │   └── exceptions.py
│       ├── models/
│       │   ├── __init__.py
│       │   ├── post.py
│       │   ├── comment.py
│       │   ├── vote.py
│       │   ├── tag.py
│       │   └── post_tag.py
│       ├── schemas/
│       │   ├── __init__.py
│       │   ├── post.py
│       │   ├── comment.py
│       │   ├── vote.py
│       │   └── search.py
│       ├── repositories/
│       │   ├── __init__.py
│       │   ├── interfaces.py
│       │   ├── post_repository.py
│       │   ├── comment_repository.py
│       │   ├── vote_repository.py
│       │   └── search_repository.py
│       ├── services/
│       │   ├── __init__.py
│       │   ├── post_service.py
│       │   ├── comment_service.py
│       │   ├── vote_service.py
│       │   ├── search_service.py
│       │   └── permission_service.py
│       ├── routers/
│       │   ├── __init__.py
│       │   ├── post_router.py
│       │   ├── comment_router.py
│       │   ├── vote_router.py
│       │   └── search_router.py
│       └── search/
│           ├── __init__.py
│           ├── search_context.py
│           └── strategies/
│               ├── __init__.py
│               ├── base.py
│               ├── keyword_strategy.py
│               ├── tag_strategy.py
│               └── date_strategy.py
│
├── notification-service/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── .env
│   ├── .env.example
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/
│   │       ├── 001_create_notifications.py
│   │       └── 002_create_preferences.py
│   └── app/
│       ├── main.py
│       ├── config.py
│       ├── core/
│       │   ├── __init__.py
│       │   ├── database.py
│       │   ├── http_client.py
│       │   ├── redis_client.py
│       │   ├── dependencies.py
│       │   └── exceptions.py
│       ├── models/
│       │   ├── __init__.py
│       │   ├── notification.py
│       │   └── preference.py
│       ├── schemas/
│       │   ├── __init__.py
│       │   ├── notification.py
│       │   └── preference.py
│       ├── repositories/
│       │   ├── __init__.py
│       │   ├── interfaces.py
│       │   ├── notification_repository.py
│       │   └── preference_repository.py
│       ├── services/
│       │   ├── __init__.py
│       │   ├── notification_service.py
│       │   └── notification_factory.py
│       ├── routers/
│       │   ├── __init__.py
│       │   ├── notification_router.py
│       │   └── preference_router.py
│       ├── workers/
│       │   ├── __init__.py
│       │   └── stream_consumer.py
│       └── websocket/
│           ├── __init__.py
│           ├── manager.py
│           └── router.py
│
├── frontend/
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── package.json
│   ├── jsconfig.json
│   ├── .env
│   ├── .env.example
│   ├── public/
│   │   └── index.html
│   └── src/
│       ├── main.jsx
│       ├── App.jsx
│       ├── styles/
│       │   ├── global.css
│       │   ├── variables.css
│       │   └── utilities.css
│       ├── api/
│       │   ├── client.js
│       │   ├── auth.api.js
│       │   ├── forum.api.js
│       │   └── notification.api.js
│       ├── socket/
│       │   ├── socket.js
│       │   └── useSocket.js
│       ├── store/
│       │   ├── auth.store.js
│       │   ├── notification.store.js
│       │   └── ui.store.js
│       ├── hooks/
│       │   ├── useAuth.js
│       │   ├── usePosts.js
│       │   ├── useComments.js
│       │   └── useNotifications.js
│       ├── components/
│       │   ├── ui/
│       │   │   ├── Button.jsx
│       │   │   ├── Button.css
│       │   │   ├── Input.jsx
│       │   │   ├── Input.css
│       │   │   ├── Modal.jsx
│       │   │   ├── Modal.css
│       │   │   ├── Avatar.jsx
│       │   │   ├── Avatar.css
│       │   │   ├── Badge.jsx
│       │   │   ├── Badge.css
│       │   │   ├── Spinner.jsx
│       │   │   ├── Spinner.css
│       │   │   ├── Toast.jsx
│       │   │   ├── Toast.css
│       │   │   ├── Pagination.jsx
│       │   │   └── Pagination.css
│       │   ├── layout/
│       │   │   ├── Navbar.jsx
│       │   │   ├── Navbar.css
│       │   │   ├── Sidebar.jsx
│       │   │   ├── Sidebar.css
│       │   │   ├── PageWrapper.jsx
│       │   │   └── PageWrapper.css
│       │   ├── auth/
│       │   │   ├── LoginForm.jsx
│       │   │   ├── LoginForm.css
│       │   │   ├── RegisterForm.jsx
│       │   │   ├── RegisterForm.css
│       │   │   └── ProtectedRoute.jsx
│       │   ├── posts/
│       │   │   ├── PostCard.jsx
│       │   │   ├── PostCard.css
│       │   │   ├── PostList.jsx
│       │   │   ├── PostList.css
│       │   │   ├── PostEditor.jsx
│       │   │   ├── PostEditor.css
│       │   │   ├── PostDetail.jsx
│       │   │   └── PostDetail.css
│       │   ├── comments/
│       │   │   ├── CommentTree.jsx
│       │   │   ├── CommentTree.css
│       │   │   ├── CommentCard.jsx
│       │   │   ├── CommentCard.css
│       │   │   ├── CommentEditor.jsx
│       │   │   └── CommentEditor.css
│       │   ├── votes/
│       │   │   ├── VoteButton.jsx
│       │   │   └── VoteButton.css
│       │   ├── notifications/
│       │   │   ├── NotificationBell.jsx
│       │   │   ├── NotificationBell.css
│       │   │   ├── NotificationPanel.jsx
│       │   │   ├── NotificationPanel.css
│       │   │   ├── NotificationItem.jsx
│       │   │   └── NotificationItem.css
│       │   └── search/
│       │       ├── SearchBar.jsx
│       │       ├── SearchBar.css
│       │       ├── SearchResults.jsx
│       │       └── SearchResults.css
│       ├── pages/
│       │   ├── HomePage.jsx
│       │   ├── HomePage.css
│       │   ├── PostPage.jsx
│       │   ├── PostPage.css
│       │   ├── CreatePostPage.jsx
│       │   ├── CreatePostPage.css
│       │   ├── SearchPage.jsx
│       │   ├── SearchPage.css
│       │   ├── LoginPage.jsx
│       │   ├── LoginPage.css
│       │   ├── RegisterPage.jsx
│       │   ├── RegisterPage.css
│       │   ├── ProfilePage.jsx
│       │   └── ProfilePage.css
│       │   └── dashboards/
│       │       ├── AdminDashboard.jsx
│       │       ├── AdminDashboard.css
│       │       ├── ModeratorDashboard.jsx
│       │       ├── ModeratorDashboard.css
│       │       ├── MemberDashboard.jsx
│       │       └── MemberDashboard.css
│       └── utils/
│           ├── formatDate.js
│           ├── mentionParser.js
│           └── constants.js
```

---

## Design Pattern → File Mapping (Quick Reference)

| Pattern | File |
|---|---|
| Singleton (DB) | `*/core/database.py` in auth/forum/notification services |
| Singleton (Redis) | `forum-service/core/redis_client.py`, `notification-service/core/redis_client.py` |
| Singleton (WS) | `notification-service/websocket/manager.py` |
| Singleton (HTTP) | `forum-service/core/http_client.py`, `notification-service/core/http_client.py` |
| Factory (tokens) | `auth-service/services/token_factory.py` |
| Factory (notifications) | `notification-service/services/notification_factory.py` |
| Strategy (search) | `forum-service/search/strategies/` |
| Strategy (permissions) | `auth-service/services/permission_service.py` |
| Repository (all) | `*/repositories/` in auth/forum/notification services |

## SOLID → File Mapping (Quick Reference)

| Principle | Where |
|---|---|
| S — Single Responsibility | router / service / repository split in every module |
| O — Open/Closed | `search/strategies/` — add strategy, never edit existing |
| L — Liskov Substitution | services depend on abstract repository contracts |
| D — Dependency Inversion | `*/repositories/interfaces.py` — services depend on abstract, not concrete |
