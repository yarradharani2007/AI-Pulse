# AI Pulse roadmap

See [progress](PROGRESS.md) for historical work. Boxes track acceptance under the revised scope.

Implement the complete project in exactly five main phases.

Phase 0 is already completed.

---

## Phase 1 — AI Intelligence Service and Data Intelligence

Build and validate the core AI system independently before developing the Application Backend Service.

- [x] **1.1 — AI service foundation**

  - Inspect the existing repository.
  - Review completed Phase 0 work.
  - Define architecture and service boundaries.
  - Initialize the AI Service.
  - Configure Python dependencies.
  - Implement environment configuration.
  - Add structured logging.
  - Add health endpoints.
  - Establish the initial test framework.
  - Set up local PostgreSQL and pgvector development infrastructure.

- [ ] **1.2 — AI database foundation**

  - Design the AI database.
  - Configure SQLAlchemy.
  - Configure Alembic.
  - Implement source and article models.
  - Add initial migrations.
  - Create database integration tests.

- [ ] **1.3 — Source ingestion**

  - Implement source adapter interfaces.
  - Verify official source endpoints.
  - Implement at least three working source adapters.
  - Implement asynchronous fetching.
  - Add timestamp normalization.
  - Persist articles and fetch history.
  - Test source failures and retries.

- [ ] **1.4 — Content processing and duplicate detection**

  - Clean and normalize content.
  - Normalize URLs.
  - Implement exact duplicate detection.
  - Implement near-duplicate detection.
  - Implement news event grouping.
  - Add database uniqueness constraints.
  - Test repeated and concurrent ingestion.

- [ ] **1.5 — LLM and embedding providers**

  - Implement provider interfaces.
  - Add mock providers.
  - Add configurable LLM providers.
  - Add local embedding support.
  - Implement structured output validation.
  - Add usage tracking and token budgets.

- [ ] **1.6 — Embeddings and vector storage**

  - Implement document chunking.
  - Generate embeddings.
  - Persist vectors in pgvector.
  - Implement embedding versioning.
  - Support incremental reprocessing.
  - Test vector storage and retrieval.

- [ ] **1.7 — Hybrid RAG**

  - Implement full-text search.
  - Implement vector similarity search.
  - Add metadata filters.
  - Implement Reciprocal Rank Fusion.
  - Add relevance validation.
  - Add recency-aware ranking.
  - Implement evidence selection and citations.

- [ ] **1.8 — Structured summarization**

  - Implement article summaries.
  - Implement event-level summaries.
  - Validate structured outputs.
  - Preserve source evidence.
  - Add summary caching and versioning.

- [ ] **1.9 — LangGraph agent**

  - Implement query classification.
  - Implement read-only tools.
  - Implement retrieval workflows.
  - Add grounded response generation.
  - Add citation validation.
  - Implement streaming support.
  - Add prompt injection protection.

- [ ] **1.10 — AI tool catalog and digest intelligence**

  - Implement verified AI tool and model catalog.
  - Implement tool search and comparison.
  - Implement daily and weekly digest generation logic.
  - Implement hierarchical summarization for long catch-up periods.
  - Expose authenticated internal AI APIs.

### Phase 1 acceptance criteria

  - AI Service runs independently.
  - At least three verified sources work.
  - Article metadata is accurately stored.
  - Repeated ingestion does not create duplicates.
  - News event grouping preserves source references.
  - Embeddings are generated and stored.
  - Hybrid retrieval returns relevant evidence.
  - Structured summaries contain valid citations.
  - LangGraph answers supported questions.
  - Unsupported questions do not produce fabricated answers.
  - Tool catalog information includes verification metadata.
  - Core tests run without paid AI calls.
  - Internal API contracts are documented.

Use manual or CLI-based pipeline execution before introducing full asynchronous scheduling.

Stop after Phase 1 and wait for my approval.

---

## Phase 2 — Application Backend and Event-Driven Architecture

- [ ] **2.1 — Application backend foundation**

  - Initialize the second FastAPI service.
  - Configure dependencies.
  - Implement environment settings.
  - Configure structured logging.
  - Add health endpoints.
  - Establish service boundaries.

- [ ] **2.2 — Application database and authentication**

  - Design the application database.
  - Configure SQLAlchemy and Alembic.
  - Implement user models.
  - Implement registration and login.
  - Implement JWT authentication.
  - Implement refresh token rotation and revocation.
  - Add authorization tests.

- [ ] **2.3 — Internal service communication**

  - Implement authenticated AI Service clients.
  - Define internal API contracts.
  - Configure timeouts and connection pooling.
  - Implement bounded retries.
  - Propagate correlation IDs.
  - Implement failure handling.
  - Add service contract tests.

- [ ] **2.4 — RabbitMQ and Celery infrastructure**

  - Configure RabbitMQ.
  - Configure service-owned Celery workers.
  - Define queues and routing.
  - Configure Celery Beat.
  - Implement task retry policies.
  - Implement dead-letter handling.
  - Add worker health and backlog visibility.

- [ ] **2.5 — Event-driven AI processing**

  - Convert validated manual ingestion workflows into background tasks.
  - Implement domain events.
  - Implement transactional outbox publishing.
  - Implement idempotent consumers.
  - Implement failure recovery.
  - Prevent duplicate processing.
  - Test worker crashes and message redelivery.

- [ ] **2.6 — Redis and API performance**

  - Configure Redis.
  - Implement cache-aside caching.
  - Implement cache invalidation.
  - Add rate limiting.
  - Add safe distributed coordination.
  - Implement graceful degradation.

- [ ] **2.7 — News and digest APIs**

  - Implement public news APIs.
  - Implement search and filtering.
  - Implement cursor-based pagination.
  - Implement bookmark APIs.
  - Implement daily and weekly digest scheduling.
  - Implement digest retrieval APIs.

- [ ] **2.8 — Chat backend**

  - Implement chat sessions.
  - Implement message persistence.
  - Connect to the LangGraph agent.
  - Implement authenticated streaming.
  - Handle partial responses and failed generations.
  - Enforce user resource ownership.

- [ ] **2.9 — Catch Me Up**

  - Implement activity checkpoints.
  - Implement missed-update selection through the AI Service.
  - Implement catch-up snapshots.
  - Implement asynchronous generation.
  - Implement status APIs.
  - Implement explicit acknowledgment.
  - Handle concurrent sessions and late-discovered articles.

- [ ] **2.10 — Notification system**

  - Implement notification persistence.
  - Consume published update events.
  - Implement notification workers.
  - Implement read and unread status.
  - Implement SSE notification streaming.
  - Implement browser push backend.
  - Implement throttling and duplicate prevention.
  - Handle expired subscriptions.

### Phase 2 acceptance criteria

  - Both FastAPI services run independently.
  - Services communicate through authenticated APIs and events.
  - Each service accesses only its own database.
  - Users can register and log in securely.
  - Scheduled ingestion runs automatically.
  - AI processing runs asynchronously.
  - Failed tasks can be retried safely.
  - Outbox recovery works after process failures.
  - Duplicate events do not create duplicate notifications.
  - News, search and digest APIs work.
  - Chat sessions and streaming work.
  - Catch-up sessions preserve unacknowledged updates.
  - Notification history and real-time delivery work.
  - Backend integration and contract tests pass.

Stop after Phase 2 and wait for my approval.

---

## Phase 3 — Frontend and Complete Application Integration

- [ ] **3.1 — Frontend foundation**

  - Initialize React and TypeScript.
  - Configure Vite and Tailwind CSS.
  - Configure React Router.
  - Configure TanStack Query.
  - Establish reusable UI components.
  - Configure frontend environment variables.

- [ ] **3.2 — Authentication interface**

  - Registration.
  - Login.
  - Session handling.
  - Protected routes.
  - Secure refresh behavior.
  - Logout.

- [ ] **3.3 — Dashboard and news feed**

  - Latest developments.
  - News cards.
  - Category filters.
  - Source filters.
  - Date filters.
  - Search.
  - Pagination.
  - Loading and error states.

- [ ] **3.4 — Update details and digests**

  - Structured summaries.
  - Source citations.
  - Related updates.
  - Daily briefing.
  - Weekly briefing.
  - Digest history.

- [ ] **3.5 — AI assistant interface**

  - Chat layout.
  - Streaming responses.
  - Conversation history.
  - Suggested questions.
  - Clickable citations.
  - Error handling.

- [ ] **3.6 — AI tool and model catalog**

  - Tool search.
  - Capability filters.
  - Verified model information.
  - Tool comparison.
  - Official documentation links.

- [ ] **3.7 — Catch Me Up interface**

  - Missed update count.
  - Date range.
  - Generation status.
  - Consolidated briefing.
  - Important developments.
  - Acknowledge functionality.

- [ ] **3.8 — Notifications and PWA**

  - Notification center.
  - Unread count.
  - SSE integration.
  - Service worker.
  - Browser push subscription.
  - Notification settings.
  - Reconnection and recovery behavior.

- [ ] **3.9 — Bookmarks, settings and UI improvements**

  - Saved updates.
  - Account settings.
  - Responsive layouts.
  - Accessibility.
  - Keyboard navigation.
  - Empty states.
  - Error boundaries.

- [ ] **3.10 — Complete integration**

  - Connect all frontend modules to public backend APIs.
  - Remove temporary mock UI data.
  - Validate authentication flows.
  - Validate streaming flows.
  - Validate notification delivery.
  - Add frontend component and integration tests.

### Phase 3 acceptance criteria

  - Users can register and log in.
  - Users can browse and search updates.
  - Original source references are accessible.
  - Daily and weekly digests are available.
  - AI chat streams grounded answers.
  - Tool catalog and comparison functionality work.
  - Returning users can view and acknowledge missed updates.
  - Notifications appear in real time.
  - Browser push works in supported environments.
  - Bookmarks work.
  - Frontend and backend are fully integrated.
  - Responsive and accessible layouts are implemented.

Stop after Phase 3 and wait for my approval.

---

## Phase 4 — Testing, AI Evaluation, Security and Optimization

Testing must occur throughout all earlier phases. This phase focuses on comprehensive system validation.

- [ ] **4.1 — Unit testing**

Cover:

  - Source adapters.
  - URL normalization.
  - Timestamp processing.
  - Duplicate detection.
  - Event grouping.
  - Chunking.
  - Embedding provider interfaces.
  - Retrieval ranking.
  - Summary validation.
  - Authentication.
  - Catch-up calculations.
  - Notification logic.

- [ ] **4.2 — Integration testing**

Use real local infrastructure or isolated test containers where appropriate.

Test:

  - PostgreSQL.
  - pgvector.
  - RabbitMQ.
  - Redis.
  - Celery.
  - Alembic migrations.
  - Internal REST communication.
  - Event contracts.
  - Transactional outbox.
  - Idempotent consumers.
  - Authentication flows.

- [ ] **4.3 — RAG and agent evaluation**

Create a version-controlled evaluation dataset containing:

  - Date-specific questions.
  - Exact model-name queries.
  - Semantic queries.
  - Tool comparison questions.
  - Unsupported questions.
  - Conflicting evidence.
  - Stale information.
  - Invalid citation scenarios.
  - Prompt injection inside retrieved articles.

Evaluate:

  - Retrieval Recall@K.
  - Mean Reciprocal Rank where applicable.
  - Answer relevance.
  - Groundedness.
  - Citation validity.
  - Citation support.
  - Temporal accuracy.
  - Appropriate refusal when evidence is insufficient.
  - Response latency.
  - Token usage.

Compare vector-only, keyword-only and hybrid retrieval using the same dataset.

Document actual evaluation results and limitations.

Do not invent benchmark results.

- [ ] **4.4 — Failure recovery testing**

Test:

  - External source failure.
  - AI Service unavailability.
  - Application Backend failure.
  - RabbitMQ unavailability.
  - Worker crashes.
  - Message redelivery.
  - Outbox publisher crashes.
  - Redis unavailability.
  - LLM provider failure.
  - Invalid LLM output.
  - Duplicate events.
  - Concurrent ingestion.
  - Concurrent user sessions.
  - Notification delivery failures.
  - Expired push subscriptions.

- [ ] **4.5 — Security testing**

Validate:

  - Authentication and authorization.
  - Cross-user resource access prevention.
  - Refresh token security.
  - SSRF protection.
  - Input validation.
  - Prompt injection protection.
  - Rate limiting.
  - Secret management.
  - Dependency vulnerabilities.
  - Internal service authentication.
  - SSE authentication.
  - Secure browser token handling.

- [ ] **4.6 — End-to-end testing**

Use Playwright to test:

  - Registration and login.
  - News browsing.
  - Search.
  - Bookmarking.
  - Chat.
  - Catch Me Up.
  - Notification workflows.
  - Logout.

Use mock AI providers where appropriate for deterministic tests.

- [ ] **4.7 — Performance and optimization**

Measure:

  - API response latency.
  - Retrieval latency.
  - Chat time to first token.
  - Worker throughput.
  - Queue backlog.
  - Cache hit rate.
  - Database query performance.
  - Resource consumption.
  - LLM token usage.

Use Locust or k6 for controlled load testing.

Optimize measured bottlenecks rather than applying premature optimizations.

### Phase 4 acceptance criteria

  - Critical unit tests pass.
  - Integration tests pass.
  - Service contract tests pass.
  - End-to-end tests pass.
  - AI evaluation results are documented.
  - Failure recovery behavior is verified.
  - Critical security issues are resolved.
  - Performance measurements are documented.
  - Known limitations are explicitly recorded.

Stop after Phase 4 and wait for my approval.

---

## Phase 5 — Docker, CI/CD, Deployment and Observability

- [ ] **5.1 — Production containerization**

Create independent production-oriented Dockerfiles for:

  - AI Intelligence Service.
  - Application Backend Service.
  - Frontend.

Configure appropriate worker and scheduler processes.

Use:

  - Multi-stage builds where beneficial.
  - Non-root containers where practical.
  - Minimal compatible base images.
  - Dependency caching.
  - Health checks.
  - Graceful shutdown.
  - Environment-based configuration.

- [ ] **5.2 — Complete Docker Compose environment**

Configure:

  - Frontend.
  - Application Backend.
  - AI Intelligence Service.
  - PostgreSQL with pgvector.
  - RabbitMQ.
  - Redis.
  - AI Celery workers.
  - Application Celery workers.
  - Scheduler processes.
  - Outbox publishers where required.

Use persistent volumes.

Use private internal networks.

Expose only necessary public ports.

Ensure service startup handles dependency readiness correctly.

Document database initialization and migration commands.

Provide a reliable local startup workflow.

- [ ] **5.3 — GitHub Actions CI**

Implement workflows for:

  - Python linting.
  - Python type checking.
  - AI Service tests.
  - Application Backend tests.
  - Frontend linting.
  - Frontend tests.
  - Service contract validation.
  - Integration tests.
  - Dependency vulnerability scanning.
  - Secret scanning.
  - Docker image builds.

Use path-based workflow optimization where appropriate.

Do not require paid LLM calls in CI.

- [ ] **5.4 — Observability**

Implement:

  - Structured logs.
  - Correlation IDs.
  - Service health checks.
  - Request latency metrics.
  - Error rate metrics.
  - Queue backlog metrics.
  - Worker task metrics.
  - Ingestion success and failure metrics.
  - Notification delivery metrics.
  - Cache hit metrics.
  - LLM usage metrics.
  - Distributed tracing where practical.

Do not log sensitive credentials or private data.

Keep monitoring infrastructure proportional to project requirements.

- [ ] **5.5 — Deployment planning**

Evaluate suitable deployment options based on:

  - Infrastructure cost.
  - PostgreSQL and pgvector support.
  - RabbitMQ support.
  - Redis support.
  - Worker hosting.
  - Persistent storage.
  - Networking.
  - HTTPS.
  - Resource requirements.
  - Operational complexity.

Explain estimated infrastructure requirements and costs before selecting a provider.

Do not deploy to paid infrastructure without approval.

- [ ] **5.6 — Deployment and recovery**

After approval:

  - Configure production environment variables.
  - Configure HTTPS.
  - Configure database migrations.
  - Configure persistent storage.
  - Configure backups.
  - Deploy approved services.
  - Execute deployment smoke tests.
  - Validate application functionality.
  - Document rollback procedures.
  - Document database backup and restore.
  - Verify recovery procedures where practical.

Do not execute destructive production migrations automatically.

- [ ] **5.7 — Final documentation and release**

Complete:

  - README.
  - Setup instructions.
  - Architecture documentation.
  - API documentation.
  - Database diagrams.
  - RAG documentation.
  - Event flow documentation.
  - Security documentation.
  - Testing results.
  - Deployment instructions.
  - Troubleshooting guide.
  - Known limitations.
  - Future enhancements.
  - Final project demonstration workflow.

### Phase 5 acceptance criteria

  - The complete application runs locally through documented Docker Compose commands.
  - Services can be built independently.
  - CI workflows execute successfully.
  - Health checks and monitoring are available.
  - Secrets are managed securely.
  - Deployment instructions are reproducible.
  - Backup and rollback procedures are documented.
  - Approved deployment passes smoke tests.
  - Final documentation accurately reflects the implementation.

Stop after Phase 5 and provide the final project completion report.
