# Phase 1 decisions and execution flow

This records the implemented Python service. The [overview](overview.md) covers the eventual system. The [runbook](../../ai-service/README.md) contains setup and examples.

## Collection and publication

FastAPI serves nine routes from app/main.py. Startup validates settings before accepting traffic. The lifespan owns the HTTP client and emits JSON startup and shutdown events. Application logs allow only fixed event names and exception types. Keep debug off. Avoid logging request bodies at the gateway.

The internal ingestion call is synchronous for this phase. A job queue would reduce latency for large batches but requires durable job state and recovery. Use small batches. The planned application scheduler can initiate collection later. Provide a suitable timeout and inspect per-source failures. The service has no autonomous polling loop.

1. Collector fetches only configured HTTPS feeds concurrently. It uses per-process cooldowns, bounded retries on transient errors, timeouts and a response size limit. It reads only publisher-provided feed text. Review source terms before redistribution. One bad feed can coexist with successful results.
2. Processing strips HTML and inline web links, normalizes tracking parameters, checks dates and filters topics. Exact URL identity catches repeated fetches. Near-duplicates use title and body word-set overlap within five days, with a numeric title guard. This inexpensive heuristic misses paraphrases that a semantic duplicate detector might find. Related URLs remain attached to the representative story. Grouping does not establish independent corroboration.
3. The provider ranks sentences and labels the article. Mock mode uses term overlap and rules. The optional LangChain OpenAI adapter requests a typed selection with token metadata. The service validates the index bounds and scores, constructs extracts and attaches the original source. Significance is a category-based reading suggestion. Short input can produce an insufficient summary. No model has tools or permission to fetch URLs.
4. The store checks existing stories before summarization and encoding. A process lock serializes writes. Repeated URLs reuse stored content, so publisher revisions at an unchanged URL currently need reindexing. In-memory storage supports local demonstrations. PostgreSQL persists stories, raw metadata and chunk vectors in the AI-owned content schema.

## Retrieval and dialogue

An embedding represents text as a numerical vector. Nearby directions can represent similar meaning despite different wording. BGE small English runs locally on CPU, using 384 dimensions. Use English text for this baseline. Windows caches the downloaded weights in the ignored virtual environment. Each chunk contains a title and up to 180 words, overlapping by 30 words. Exact cosine search suits the small initial corpus. PostgreSQL retains the top 200 matching chunks before grouping by story. Larger deployments should evaluate approximate indexing, batch loading and connection pooling.

RAG supplies retrieved evidence at request time. Free-form generation could introduce unsupported statements. Here, even the optional LLM can only select excerpt indices. The service assembles dated excerpts and numbered citations. A citation verifies provenance within the indexed data. It does not validate the publisher's assertions or check that a link still resolves. Callers must trust and authenticate their input sources.

LangGraph state holds the request, normalized question, comparison flag, retrieved hits and final answer.

- **plan** recognizes greetings, combines a supplied previous question with short follow-ups and resolves publication windows using the supplied time zone. Greetings go straight to END. Today and yesterday use local midnight. Weeks start Monday. Latest and recent default to seven days. For other windows, supply explicit bounds.
- **retrieve** filters by publication date and optional category, ranks by cosine similarity and screens candidate text for topic overlap. Broad news requests prioritize importance and recency among candidates. The similarity threshold is heuristic. It needs evaluation on a labeled corpus.
- **generate** assembles bounded context, validates selected indices and article links and returns excerpts with citations. Comparison requests require two stories and matching question terms. Missing evidence yields insufficient. Outages return HTTP 503. The graph terminates without an autonomous loop. The calling backend owns conversation history and supplies previous_question as needed.

## Data ownership and operational limits

Only the Python service migrates content.stories and content.chunks. Apply the numbered SQL migration explicitly. Do not let the application backend migrate this schema. A database administrator provisions vector where extension permissions are restricted. The FastAPI application backend will own app data, access control, schedules and digest delivery. The Python digest endpoint generates on-demand daily content only.

The local single-worker design does not provide distributed locking, authentication, durable task retries, streaming, article refresh or automated source licensing checks. Use a trusted network. Keep the public gateway and production deployment separate from this phase.
