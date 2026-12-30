# AI Pulse architecture

[Project overview](../../README.md) | [Delivery plan](../../ROADMAP.md) | [Git workflow](../git-workflow.md)

This design describes the planned system. Phase 0 contains documentation only. The service boundaries follow the agreed stack. Schema names, job handling and internal API contracts are proposals for review before implementation.

## Service boundaries

```mermaid
flowchart LR
    UI[React browser app] -->|Public HTTPS API| API[Spring Boot]
    API -->|Internal HTTP API| AI[FastAPI]
    API -->|Application data| DB[(PostgreSQL)]
    AI -->|Articles and vectors| DB
    API -->|Optional cache| Cache[(Redis)]
    AI -->|Read| News[RSS and permitted APIs]
    AI -->|Provider interface| Model[Mock or configured model]
```

Arrows show who initiates each call. React renders feeds, article details, preferences and chat. It sends requests only to Spring Boot. This gives authentication, authorization, input validation and rate limiting a single public entry point. Service credentials stay on the server.

Spring Boot owns user-facing behavior, including bookmarks, history, personalization, scheduling and digests. It validates access before requesting evidence or returning cached results. FastAPI owns ingestion, article processing, summarization, retrieval and the controlled LangGraph workflow. Keeping that API internal lets the AI pipeline evolve independently. The extra network call requires documented request and response schemas, deadlines and predictable errors.

## Proposed PostgreSQL ownership

| Schema | Sole migration owner | Data and access |
| --- | --- | --- |
| content | Python AI service | Sources, articles, categories, publication dates, summaries, chunks and pgvector embeddings. Spring Boot requests content through the internal API. |
| app | Java backend | Users, preferences, bookmarks, conversations, messages, schedules and digests. Bookmarks store stable article IDs. FastAPI receives only the context needed for the request. |

One PostgreSQL instance simplifies local setup. Separate schemas and scoped database roles reduce migration conflicts. Each service writes only its own schema and versions its own migrations. The trade-off is that resolving a bookmark requires an API call. If an article disappears, show it as unavailable and preserve the bookmark. Agree on ID stability, deletion behavior, extension provisioning and migration ownership before Module 1.6. Record that decision here and revisit it in Module 2.2.

Redis can cache frequently requested feeds once measurements justify it. Expire or invalidate entries after content changes. A cache miss should fall back to the owning service. Keep personalized results isolated by user.

## Scheduled news ingestion

```mermaid
sequenceDiagram
    participant B as Spring Boot
    participant A as FastAPI
    participant S as News sources
    participant D as Content schema
    B->>A: Submit collection window and job key
    A-->>B: Return new or existing job ID
    A->>S: Fetch permitted feeds within rate limits
    S-->>A: Articles and source metadata
    A->>A: Normalize, validate dates and deduplicate
    A->>A: Summarize, classify, rank and embed new content
    A->>D: Save validated results with source URLs
    B->>A: Request job status
    A-->>B: Return counts and source failures
```

Collection can take longer than an HTTP request. The proposed asynchronous flow acknowledges a job before processing finishes. Spring Boot prevents overlapping schedules. FastAPI uses the same job key on retries to avoid duplicate work. Decide how jobs survive restarts before adopting this contract.

Bound source retries and record partial failures. Treat article text as untrusted input. Validate structured model output, keep original dates and links, and exclude unsupported summaries. Use fixtures and a mock provider for repeatable tests.

## Conversational requests

```mermaid
sequenceDiagram
    participant U as React
    participant B as Spring Boot
    participant A as FastAPI
    participant D as Content schema
    U->>B: Ask a question in a conversation
    B->>B: Verify identity and conversation ownership
    B->>A: Send question and relevant context
    A->>A: Resolve intent, topic and date range
    opt Evidence needed
        A->>D: Retrieve relevant passages and metadata
        D-->>A: Return matches with dates and URLs
    end
    alt Evidence supports the answer
        A-->>B: Grounded answer and original citations
    else Insufficient evidence
        A-->>B: Explain the gap or ask for clarification
    end
    B->>B: Store the authorized conversation turn
    B-->>U: Return answer and available sources
```

For a question about this week's releases, resolve the date range using the user's time zone and filter by publication date. A follow-up can reuse verified context when sufficient. The initial design uses a synchronous request with a deadline so the reader gets an answer in the same interaction. If retrieval times out, report temporary unavailability separately from a successful search with no matches. Avoid duplicating saved messages on retries.

## Verification plan

Test adapters and grounding with fixed articles before enabling a live provider. Contract tests should cover job retries, missing articles, invalid citations and timeouts. Backend tests should reject access to another user's conversations. Browser tests should confirm that source links open the original articles and that chat handles missing evidence.
