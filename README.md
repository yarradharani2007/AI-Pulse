# AI Pulse

An agentic AI intelligence platform that discovers, verifies, summarizes and delivers personalized AI updates using RAG, multi-agent workflows and automated data pipelines.

**Status** - Phase 1, AI service foundation. The [Python package and setup guide](ai-service/README.md) are available. FastAPI now serves API documentation locally. News and chat features are planned.

## What a daily update will include

A reader will be able to browse model releases, developer tools and research papers, then ask questions such as "Which models were released this week?" Each summary will include key takeaways, why the story matters, the publication date and a link to the original source. When the available articles cannot support an answer, the assistant will say so.

## Planned architecture

This monorepo will keep each service independently testable. The browser will call Spring Boot, which will enforce access controls and call FastAPI over an internal API.

| Component | Responsibility | Planned tools |
| --- | --- | --- |
| AI service | Ingest permitted feeds and APIs, normalize and deduplicate articles, rank and summarize news, retrieve evidence and answer questions | Python 3.12, FastAPI, Pydantic, LangChain, LangGraph, configurable LLM providers, Pytest |
| Backend | Manage users, preferences, bookmarks, chat history, scheduled collection, digests and notifications | Java 21, Spring Boot, Spring Data JPA, Spring Security, JWT, Maven, Swagger/OpenAPI, JUnit, Mockito |
| Frontend | Display the news dashboard, search, filters, article details and chat with citations | React, TypeScript, Vite, Tailwind CSS, React Router, TanStack Query, Vitest, Playwright |
| Storage | Persist application data and article embeddings, cache frequently requested data where useful | PostgreSQL, pgvector, Redis |
| Delivery | Run the services locally and validate changes in CI | Docker, Docker Compose, GitHub Actions |

Retrieval-augmented generation (RAG) will use article embeddings to find relevant passages before generating an answer. The AI service will retain source URLs and dates so readers can check the evidence. Each database schema will have one migration owner, to be documented before migrations begin. Cloud hosting remains undecided.

## Working with the repository

Git is sufficient to inspect the repository. Use Python 3.12 for the AI service. To inspect an existing checkout, run these commands from the repository root.

```powershell
git status --short --branch
git log -3 --oneline
git check-ignore -v .env
```

The last command shows which rule excludes a local environment file. No credentials or environment variables are needed yet. [The environment template](.env.example) will list settings as services are added. Keep real values in a local ignored file or environment variables.

Read [the development instructions](AGENTS.md) before contributing. Work on a feature branch and use conventional commits. Keep main stable by reviewing and testing changes before merging a pull request.

## Project documentation

- [Architecture and request flows](docs/architecture/overview.md)
- [Roadmap and completion criteria](ROADMAP.md)
- [Progress and next task](PROGRESS.md)
- [Git workflow and pull requests](docs/git-workflow.md)

## License

[MIT](LICENSE)
