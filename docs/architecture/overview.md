# AI Pulse architecture

The Python AI service exists today. The application backend, event infrastructure and browser client are planned for later phases.

```mermaid
flowchart LR
    React -->|Public REST and SSE| Backend[Application FastAPI]
    Backend -->|Authenticated internal REST| AI[AI FastAPI]
    Backend --> AppDB[(Application DB)]
    AI --> Content[(AI DB with pgvector)]
    Backend --> Redis
    Backend <--> RabbitMQ
    AI <--> RabbitMQ
    RabbitMQ --> Workers[Service-owned Celery workers]
```

Only the backend exposes public APIs. It owns identity, notifications, chat history, bookmarks and catch-up checkpoints. The AI service owns sources, articles, search, RAG, catalog and digest generation. A single PostgreSQL server hosts separate databases with independent roles and migrations. Exchange stable IDs through contracts. Never join across services.

Use REST for immediate results. In Phase 2 Celery Beat schedules jobs, RabbitMQ transports durable events, and each worker accesses only its owner's data. Transactional outboxes and idempotent consumers handle redelivery. Redis supports caching and transient fan-out. PostgreSQL remains authoritative.

See [current AI implementation](ai-service.md), [decisions](../DECISIONS.md) and [roadmap](../../ROADMAP.md).
