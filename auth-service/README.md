# Auth Service

## Project Overview

Auth Service is the identity and access layer for the Discussion Forum backend. It handles user registration, login, JWT token lifecycle, profile management, and role updates so other services can trust caller identity without duplicating auth logic.

This service is backend-only and follows a clean service/repository architecture with async PostgreSQL access.

---

## Project Structure

- `app/main.py` - FastAPI entrypoint, middleware, health, router wiring
- `app/routers/` - API route handlers (`auth_router.py`, `user_router.py`, `admin_router.py`)
- `app/services/` - business logic (`auth_service.py`, token generation, permission checks)
- `app/repositories/` - database access for users and refresh tokens
- `app/models/` - SQLAlchemy models (`User`, `RefreshToken`)
- `app/schemas/` - Pydantic request/response contracts
- `app/core/` - security, dependencies, DB setup, exceptions, logging
- `alembic/` - schema migration versions
- `alembic.ini` - migration config

---

## Core Features

### 1) Registration and Login

**What:**

- Register new users with unique username/email
- Login with credentials and receive access + refresh tokens

**Why:**

- Every action in forum and notification flows must be tied to a trusted user identity.

**How:**

- `AuthService` validates payloads and checks unique constraints via repositories
- Passwords are hashed and verified using secure hashing utilities
- Access/refresh JWT tokens are generated through token factory helpers

### 2) Token Lifecycle Management

**What:**

- Refresh access tokens
- Logout and revoke refresh tokens
- Enforce token expiration and token type checks

**Why:**

- Short-lived access tokens improve security, while refresh tokens keep UX smooth.

**How:**

- Refresh tokens are persisted in `refresh_tokens`
- Refresh endpoint validates token payload + DB state before issuing new access token
- Logout removes/revokes refresh token records

### 3) User Profile and Account Controls

**What:**

- Fetch own profile (`/auth/me`)
- Update profile details (`/auth/me`)
- Change password
- Soft-delete own account

**Why:**

- Users need controlled self-service account management without admin intervention.

**How:**

- Auth dependencies resolve current user from bearer token
- Service layer enforces ownership and validation rules
- Soft-delete flags preserve auditability while disabling account use

### 4) Admin User and Role Management

**What:**

- List users with pagination/filtering
- Update user roles (member/moderator/admin)

**Why:**

- Moderation and governance require centralized role control.

**How:**

- Admin router checks role-based permission guards
- Role updates flow through service + repository layers

### 5) Internal User Lookup for Other Services

**What:**

- Resolve users by username/id
- Batch public user data lookups

**Why:**

- Forum and notification services need identity data without direct DB coupling.

**How:**

- Internal endpoints return minimal required user fields
- Shared internal service key protects service-to-service calls

---

## Architecture Overview

High-level flow:

- HTTP request enters FastAPI router
- Router validates schema and auth dependency
- Service layer applies business rules
- Repository layer executes SQLAlchemy queries
- Response schema is returned to caller

Key architecture decisions:

- Clear separation: routers -> services -> repositories
- Async SQLAlchemy sessions for I/O-bound scalability
- Token + user concerns isolated from forum domain concerns
- Internal APIs instead of cross-service direct DB access

---

## Design Patterns Used

1. **Repository Pattern**
   - Encapsulates query logic in `user_repository.py` and `token_repository.py`.

2. **Service Layer Pattern**
   - Centralizes business rules in `auth_service.py` and `permission_service.py`.

3. **Dependency Injection (FastAPI Dependencies)**
   - Injects DB session and current user context per request.

---

## Database Design

Main tables:

- `users`
- `refresh_tokens`

Core constraints and behaviors:

- Unique username and email constraints
- Soft-delete flags for account lifecycle safety
- Refresh token persistence for revocation/rotation workflows
- Alembic-managed schema evolution

---

## Performance Highlights

- Async endpoints reduce thread blocking under concurrent auth traffic
- Lean internal lookup endpoints reduce payload size for service-to-service calls
- Structured repository queries keep DB access predictable and easy to optimize

Performance techniques:

- Async DB sessions and connection pooling
- Focused select fields for internal APIs
- Clear separation of write-heavy and read-heavy paths

---

## API Endpoints

| Method | Endpoint | Description |
|-------|----------|-------------|
| POST | `/auth/register` | Register user |
| POST | `/auth/login` | Login and return access/refresh tokens |
| POST | `/auth/refresh` | Create new access token from refresh token |
| POST | `/auth/logout` | Revoke refresh token |
| POST | `/auth/change-password` | Change current user password |
| GET | `/auth/me` | Get current user profile |
| PATCH | `/auth/me` | Update current user profile |
| DELETE | `/auth/me` | Soft-delete current user |
| GET | `/auth/users` | Admin user listing |
| PATCH | `/auth/users/{user_id}/role` | Admin role update |
| GET | `/auth/users/lookup` | Lookup by username |
| GET | `/auth/internal/users/lookup` | Internal lookup by username |
| GET | `/auth/users/by-id/{user_id}` | Lookup by user id |
| GET | `/auth/users/public-batch` | Batch public user lookup |
| GET | `/auth/users/batch` | Batch full user lookup |

---

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `DATABASE_URL` | ✅ | PostgreSQL connection string |
| `SECRET_KEY` | ✅ | JWT signing key |
| `ALGORITHM` | ✅ | JWT algorithm (`HS256`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | ✅ | Access token TTL |
| `REFRESH_TOKEN_EXPIRE_DAYS` | ✅ | Refresh token TTL |
| `ADMIN_EMAIL` | ✅ | Initial admin email |
| `ADMIN_USERNAME` | ✅ | Initial admin username |
| `ADMIN_PASSWORD` | ✅ | Initial admin password |
| `INTERNAL_SERVICE_KEY` | ✅ | Service-to-service auth key |
| `PROJECT_NAME` | ❌ | App name metadata |
| `ENVIRONMENT` | ❌ | Runtime environment label |
| `LOG_LEVEL` | ❌ | Logging verbosity |

---

## How to Run

### Requirements

- Python 3.11+
- PostgreSQL

### Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install uv
uv sync --frozen
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

### Docker (project root)

```bash
docker compose up -d --build auth-service auth-db
```

---

## Auth Flow (Summary)

1. User registers or logs in
2. Service validates credentials and account state
3. Access and refresh tokens are issued
4. Protected routes validate bearer token
5. Refresh/logout endpoints manage token lifecycle state

---

## Engineering Focus

This service demonstrates:

- clean auth service boundaries in a microservice backend
- secure token lifecycle and session revocation patterns
- async repository-driven persistence design
- role-based access control through service-level checks
- internal API contracts for inter-service identity lookups

---

## Why This Service Matters

This service provides the identity foundation for the whole platform. Without it, other services cannot reliably authenticate users, enforce permissions, or trust inter-service user resolution.
