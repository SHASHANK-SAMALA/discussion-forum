# Discussion Forum Project Structure

> FastAPI microservices, PostgreSQL, Redis, WebSocket, React, Nginx, Docker.

## At A Glance

```
discussion-forum/
├── docker-compose.yml
├── docker-compose.override.yml
├── .env.example
├── README.md
├── nginx/
├── auth-service/
├── forum-service/
├── notification-service/
└── frontend/
```

## What Each Part Does

- nginx: single entry point and routing layer
- auth-service: users, roles, JWT, profile, sessions
- forum-service: posts, comments, votes, search, tags
- notification-service: notifications and live WebSocket delivery
- frontend: React SPA

## Key Folder Layout

```text
auth-service/
├── alembic/
└── app/
    ├── core/
    ├── models/
    ├── schemas/
    ├── repositories/
    ├── services/
    ├── routers/
    └── utils/

forum-service/
├── alembic/
└── app/
    ├── core/
    ├── models/
    ├── schemas/
    ├── repositories/
    ├── services/
    ├── routers/
    └── search/

notification-service/
├── alembic/
└── app/
    ├── core/
    ├── models/
    ├── schemas/
    ├── repositories/
    ├── services/
    ├── routers/
    ├── workers/
    └── websocket/

frontend/
└── src/
    ├── api/
    ├── components/
    ├── hooks/
    ├── pages/
    ├── socket/
    ├── store/
    ├── styles/
    └── utils/
```

## Main Notes

- All traffic goes through nginx.
- Each service keeps a clean split between core, models, schemas, repositories, services, and routers.
- forum-service uses search strategies for flexible search logic.
- notification-service uses websocket + worker folders for real-time delivery.
- frontend keeps API calls in src/api and CSS in separate files.

## Database And Infrastructure

- auth-db: PostgreSQL on port 5433
- forum-db: PostgreSQL on port 5434
- notif-db: PostgreSQL on port 5435
- redis: shared event layer for forum and notifications

## Patterns Used

- Singleton: database, Redis, HTTP client, WebSocket manager
- Factory: tokens and notifications
- Strategy: search and permissions
- Repository: data access layer in each service
