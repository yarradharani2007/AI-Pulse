# AI Pulse roadmap

Use [PROGRESS.md](PROGRESS.md) for current status and evidence. Follow [AGENTS.md](AGENTS.md) before starting work. The [README](README.md) describes the proposed stack. Split each module into small, separately approved tasks. Test as each capability lands and record the results before advancing.

## Phase 0 - Project initialization

- **0.1 Repository setup.** Verify the Git root, preserve existing history, connect origin and isolate work on a feature branch.
- **0.2 Repository structure.** Add ignore rules and a safe environment template. Introduce service directories when they have content.
- **0.3 Project instructions.** Document the product, service boundaries and permanent engineering rules.
- **0.4 Planning and tracking.** Map the phases and record completed work, verification and the next task.
- **0.5 Architecture and Git workflow.** Document service responsibilities and data flow under docs/architecture/. Explain branches, conventional commits, pull requests and review in docs/git-workflow.md. Validate initialization.

**Completion criteria.** A contributor can locate the next task, explain the service boundaries and follow the Git workflow. Verify the repository layout, links and ignore rules before requesting review.

## Phase 1 - AI service development

See the [implemented service and validation instructions](ai-service/README.md) and [architecture decisions](docs/architecture/ai-service.md).

- **1.1 Python service foundation.** Set up Python 3.12, a virtual environment, dependency management, FastAPI, Pydantic settings, structured logs, a health endpoint and Pytest.
- **1.2 News ingestion.** Select reliable sources for AI news, model and tool releases and research papers. Build RSS and permitted API adapters with timeouts, retries and rate limits. Normalize title, description, URL, publication date and source. Respect source terms.
- **1.3 News processing.** Clean content, validate dates, deduplicate by URL and content, filter irrelevant items and group related developments where useful.
- **1.4 LLM integration.** Configure interchangeable providers through environment variables. Include a mock, validate structured responses, bound retries and timeouts, and record token usage when available.
- **1.5 Summarization and classification.** Produce headline, summary, key takeaways, significance, category, relevance score, source URL and publication date. Rank by relevance and importance. Treat retrieved text as untrusted data and check claims against original sources.
- **1.6 Embeddings and vector database.** Assign schema and migration ownership before Python or Java creates tables. Chunk documents, generate embeddings and store vectors with metadata in PostgreSQL using pgvector. Use an AI-owned schema, prevent duplicate embeddings, support semantic search with date and category filters and document local setup.
- **1.7 RAG pipeline.** Resolve topic and publication window, retrieve and rank passages, build grounded context, verify citations and explain insufficient evidence. Check freshness before describing news as recent.
- **1.8 LangGraph agent.** Use a controlled workflow for intent, retrieval decisions, date and topic filters, grounded answers, links and context-aware follow-ups. Prefer deterministic steps where possible.
- **1.9 AI service APIs and testing.** Document internal request and response contracts for ingestion, processing, summarization, semantic search, conversation, daily digest generation and health monitoring. Supply Swagger examples and test ingestion, duplicates, mock providers, retrieval and citations.

**Completion criteria.** Exercise the service independently with an API client and automated tests. Demonstrate ingestion through cited answers with fixtures, including duplicates, provider failures and insufficient evidence, before starting Java.

## Phase 2 - Backend development

- **2.1 Spring Boot foundation.** Configure Java 21, Maven, packages, profiles, environment settings, global exception handling, logging, health and Swagger/OpenAPI.
- **2.2 Database design.** Model users, articles, categories, sources, preferences, saved articles, conversations, messages and digests. Explain relationships, normalization, indexes and constraints. Version migrations within the agreed ownership boundaries.
- **2.3 AI integration.** Build a reusable HTTP client with contract validation, timeouts, failure handling and safe retries. Prevent duplicate processing.
- **2.4 Application APIs.** Provide latest, trending and category feeds, article details, historical search, bookmarks, chat, history and digests. Validate inputs and standardize filtering, pagination and errors.
- **2.5 Authentication and authorization.** Implement registration, login, password hashing, Spring Security, JWT handling, session controls, protected routes and per-user access checks.
- **2.6 Personalization.** Use interests, preferred categories and saved articles for rule-based feeds. Manage notification preferences.
- **2.7 Scheduling and caching.** Prevent overlapping ingestion jobs, schedule daily digest generation through the AI service and deliver notifications through an approved provider. Document Redis expiration and invalidation where caching helps.
- **2.8 Backend testing.** Use JUnit and Mockito for unit, service and controller coverage. Test database integration, AI contracts, authentication and authorization.

**Completion criteria.** Verify the backend independently before frontend work. Show that users can access only their own data and that upstream failures produce predictable API responses.

## Phase 3 - Frontend development

- **3.1 React foundation.** Set up TypeScript, Vite, Tailwind CSS, React Router, reusable components and a consistent design system.
- **3.2 News dashboard.** Build responsive views for today's news, trending stories, models, tools and research with category filters and search.
- **3.3 Article experience.** Display summaries, takeaways, significance, dates, original links, related stories and bookmarks.
- **3.4 Chat.** Support suggested questions, history, citations, loading and errors. Add streaming if the agreed API supports it.
- **3.5 Accounts and preferences.** Build registration, login, profile, topic preferences, saved articles and personalized dashboards.
- **3.6 API integration.** Use a reusable Spring Boot client and TanStack Query. Cover loading, empty and error states. Test responsiveness, accessibility and usability.

**Completion criteria.** Verify key journeys with Vitest and Playwright. Confirm browser requests go through Spring Boot and that readers can follow citations to their sources.

## Phase 4 - Complete system testing

- **4.1 Integration.** Run Python and Java unit and integration suites, React component tests, API contracts and end-to-end journeys.
- **4.2 AI evaluation.** Build a small dataset with expected outcomes for retrieval, grounded answers, citation correctness, duplicates, missing evidence and prompt-injection resistance.
- **4.3 Reliability and access.** Exercise authentication, authorization, rate limiting, performance and recovery from failures.

**Completion criteria.** Record expected and actual outcomes, regressions and unresolved risks. Base readiness claims on executed checks.

## Phase 5 - Docker and containerization

- **5.1 Images.** Explain and build a Dockerfile for each service.
- **5.2 Local stack.** Configure Docker Compose, PostgreSQL with pgvector, Redis, networking, health checks, persistent volumes and secure environment settings. Explain service discovery and communication.

**Completion criteria.** Start the complete stack locally with Compose, check service health and connectivity, and verify persistence across restarts.

## Phase 6 - CI/CD

- **6.1 Pull requests.** Introduce GitHub Actions incrementally for Python lint and tests, Java build and tests, frontend lint, tests and build, Docker image builds and dependency and security checks.
- **6.2 Delivery.** Explain triggers, jobs and failure reporting. Add a deployment workflow only after approval of the deployment strategy.

**Completion criteria.** Demonstrate pull request checks and actionable failures. Keep production deployment disabled unless explicitly authorized.

## Phase 7 - Deployment

- **7.1 Provider selection.** Compare costs, free tiers, database and vector support, scheduling, service connectivity and scaling. Obtain approval before creating resources or incurring costs.
- **7.2 Rollout.** Configure production secrets, PostgreSQL, Redis, the three services, HTTPS, CORS, logs and health monitoring. Obtain deployment approval before rollout.

**Completion criteria.** Record post-deployment smoke tests for service health, authenticated access, news and cited answers on the approved environment.

## Phase 8 - Final documentation and release

- **8.1 Handoff.** Complete the README, architecture, AI workflows, API contracts, schema, setup, deployment, security considerations, limitations and UI screenshots.
- **8.2 Release.** Prepare GitHub release notes and review the version and target commit. Obtain approval before tagging or publishing.

**Completion criteria.** Verify setup from the documentation, reconcile limitations with test results and record the approved release and tag when published.
