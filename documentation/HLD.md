# High Level Design (HLD)

## Architecture Overview

![System Architecture](./HLD.png)

The system follows a microservices architecture with clear service boundaries, independent data stores, and event-driven communication for notification workflows.

---

## Layer 1: Client Layer

The client is a browser-based frontend.

- Uses REST APIs for standard operations
- Uses WebSockets for real-time updates
- Connects through Nginx as the single external entry point
- Browser traffic is served over HTTPS via Nginx

---

## Layer 2:  (Nginx)

Nginx acts as the centralized gateway for all client traffic.

### Responsibilities

| Responsibility | Description |
|---------------|------------|
| Routing | Routes requests to auth, forum, notification, and frontend services |
| TLS termination | Handles HTTPS at the edge |
| WebSocket proxy | Upgrades and proxies `/ws` connections to notification service |
| Static/proxy passthrough | Proxies uploads and media paths |

### Current Implementation Notes

- Rate limiting is implemented in auth-service (SlowAPI), not at Nginx
- Active upstream config is one target per service (no multi-instance load balancing yet)

---

## Layer 3: Core Microservices

Each service is independently deployable and owns its own domain logic.

### Auth Service (internal port: 8001)

Handles identity and access management.

**Responsibilities:**
- User registration and login
- JWT access and refresh token lifecycle
- Role management and permission checks
- User lookup APIs for internal service use

**Database:**
- PostgreSQL

### Forum Service (internal port: 8002)

Handles core discussion features.

**Responsibilities:**
- Posts, comments, votes
- Search functionality
- Media upload references/paths
- Publishes domain events to Redis Streams

**Database:**
- PostgreSQL

### Notification Service (internal port: 8003)

Handles asynchronous notification delivery.

**Responsibilities:**
- Consumes events from Redis Streams
- Persists notification inbox state
- Manages WebSocket connections
- Delivers real-time and durable notifications

**Database:**
- PostgreSQL

---

## Layer 4: Data Layer

Each service owns its own persistence boundary.

| Service | Database |
|--------|----------|
| Auth Service | PostgreSQL |
| Forum Service | PostgreSQL |
| Notification Service | PostgreSQL |

Additional infrastructure:

- Redis is used as an event broker (Streams), not as the primary database of record

---

## Layer 5: Event/Messaging Layer (Redis Streams)

Inter-service communication for notifications uses event-driven messaging.

### Flow

- Forum Service publishes events (for example `new_comment`, `vote_update`, `notification`)
- Redis Streams stores and distributes these events
- Notification Service consumes relevant events
- Notification Service pushes WebSocket updates and stores notification rows

---

## Communication Flow

1. Client sends request to Nginx
2. Nginx routes request to the target service
3. Service processes request and writes to its database
4. Forum Service publishes events to Redis Streams when needed
5. Notification Service consumes events and notifies users through WebSockets

---

## Key Design Decisions

- Service isolation for maintainability and independent deployment
- Event-driven integration for notification workflows
- WebSockets for real-time user updates
- Single gateway entry point for external traffic
- Per-service database ownership to reduce coupling

---

## Security and Traffic Boundaries

- External traffic: Browser -> Nginx over HTTPS
- Internal traffic: Service-to-service communication inside Docker network (HTTP)
- JWT validation is performed inside services using shared secret configuration
- Internal service APIs are protected using an internal service key contract where applicable
