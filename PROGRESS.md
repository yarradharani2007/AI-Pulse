# AI Pulse progress

**Phase 1 - AI service development** | 2027-01-02 | [Roadmap](ROADMAP.md) | [Development instructions](AGENTS.md)

## Revised Phase 1 - Module 1.1 - 2027-01-02

**Completed locally** on `feature/ai-service-foundation` from `79973fb`. Commit pending. Next is Module 1.2 database design and ER review, awaiting approval.

Preserved existing APIs, added service settings, separate liveness and storage probes, local Compose and asynchronous tests. See [verification](docs/TESTING.md). Baseline 17 passed and two skipped. With two disposable PostgreSQL databases 22 passed and one live RSS test skipped. Ruff, pip check and focused mypy on health and config passed. No paid requests. Existing schema remains in use. Full application type checking and live RSS were outside this run.

## Historical checkpoints under the previous plan

## Phase 1 - Module 1.1 - AI service foundation

### 1.1.1 Python environment setup

- **Status.** Completed locally on `feature/ai-service-setup` from `490c0eb`. Committed in `98053f0`.
- **Work.** Used the existing checkout and a stacked branch while Phase 0 awaits merge. Installed Python 3.12.15 with uv alongside the default 3.13.3. From the repository root, recreate the ignored environment with the following PowerShell commands.

```powershell
$python = uv python find --managed-python 3.12
& $python -m venv ai-service\.venv
.\ai-service\.venv\Scripts\python.exe -m pip check
```

- **Verification.** Confirmed Python 3.12.15, distinct virtual and base prefixes, pip 25.0.1 inside the virtual environment, no broken requirements and Git exclusion of the interpreter. Only pip is installed.
- **Issues.** No setup blocker. No application or test suite yet. Review against the initialization branch until Phase 0 merges.

### 1.1.2 Project structure and dependency management

- **Status.** Completed locally on `feature/ai-service-setup`. Committed in `98053f0`.
- **Work.** Created the app package, Python 3.12 project metadata and [setup guide](ai-service/README.md). Run from source. Generate hashed requirements with uv and install with pip once dependencies exist.
- **Verification.** Python 3.12.15 imported the local package and parsed the TOML metadata. Offline uv resolution returned zero dependencies. pip check found no broken requirements.
- **Issues.** No blockers. No application server or automated test suite yet. Next task is 1.1.3.

### 1.1.3 FastAPI application initialization

- **Status.** Completed locally on `feature/ai-service-setup`. Committed in `940fd82`.
- **Work.** Added the ASGI entry point and locked 14 packages including FastAPI 0.170.7 and Uvicorn 0.58.0. See the [run instructions](ai-service/README.md).
- **Verification.** Installed with pip hash checking. pip check passed. Started Uvicorn on a temporary loopback port. GET /docs, /redoc and /openapi.json returned 200. Verified documentation markers, title, version against pyproject.toml and empty paths. Server stopped cleanly.
- **Limitations.** Browser rendering was not tested. Health checks and Pytest remain scheduled for 1.1.6 and 1.1.7. Next task is 1.1.4.

### 1.1.4 Configuration management

- **Status.** Completed on `feature/ai-service-setup`. Committed and pushed in `975a616`.
- **Work.** Added validated startup settings, optional root .env support and process overrides. FastAPI uses the configured title and debug flag. See the [configuration guide](ai-service/README.md).
- **Verification.** Hash-checked install and pip check passed. Verified defaults, template, temporary dotenv, process precedence, five invalid settings and rejection of production debug at startup. The first HTTP client failed SSL initialization after the test cleared all environment variables. Preserving system variables fixed the harness. Live /docs, /redoc and /openapi.json returned 200 and the schema reflected the overridden title.
- **Limitations.** Checks were ad hoc. Pytest coverage is planned for 1.1.7. Next task is 1.1.5, which will apply the validated log level.

## Phase 1 - Remaining implementation

The user approved the remaining Phase 1 implementation together. All rows below are local on `feature/ai-service-setup`, based on `975a616`, with commit pending. Each row leads to the next. See the [service design](docs/architecture/ai-service.md) for operational limits.

| Module | Status | Implementation and verification | Limits |
| --- | --- | --- | --- |
| 1.1.5 Logging | Completed | UTC JSON lifecycle events and exception classes. Tested level, redaction and duplicate handlers. | Uvicorn logs separately. |
| 1.1.6 Health and errors | Completed | GET /health, safe validation errors and 503 on outage. Verified live liveness and simulated error. | Liveness only. |
| 1.1.7 Tests | Completed | Pytest, offline HTTP fixtures and development lock. Verified settings precedence. | Live checks opt in. |
| 1.2 Ingestion | Completed | Four live feeds succeeded. Exercised retries, rate limits and source isolation. | Synchronous, feed text only. |
| 1.3 Processing | Completed | HTML cleanup, date checks, relevance and URL/content grouping. Tested preservation of distinct URLs. | Word overlap can miss paraphrases. |
| 1.4 Providers | Completed | Local mock and optional LangChain OpenAI selector with validation, retries and usage metadata. Tested mock and invalid selection. | No paid calls tested. |
| 1.5 Summaries | Completed | Cited excerpts, takeaways, impact guidance, category and scores. Verified insufficient text handling. | Rule-based scores and guidance in mock mode. |
| 1.6 Vectors | Completed | Local BGE embeddings, optional content schema in PostgreSQL 16 with pgvector. Verified repeat migration, deduplication, persistence and semantic ranking. | Single worker, English model. |
| 1.7 RAG | Completed | Filtered retrieval and indexed citations. Tested time windows, absent evidence and injected links. | Citation checks establish source provenance only. |
| 1.8 Agent | Completed | LangGraph planning, retrieval and evidence assembly. Tested clarification, follow-ups and comparisons. | Caller supplies prior question. |
| 1.9 APIs and testing | Completed | Seven documented paths, Swagger, live server checks and end-to-end tests. | Internal API only, no user authentication. |

**Final verification.** Ruff and pip check passed. The offline suite passed 17 tests with two integration tests skipped. The opt-in run passed all 19 tests with a disposable pgvector database, local embeddings and live OpenAI, Google AI, Hugging Face and arXiv feeds. The Uvicorn smoke test returned 200 for health, documentation, schema, summaries, processing, search, digest and chat. The test server and database stopped. Review and approval remain before saving this checkpoint or starting the backend.

## Phase 0 - Project initialization

Phase 0 entries use branch `chore/project-initialization`. Completed means the task's work and checks are finished. The commit column tracks whether the work has been saved in Git.

| Phase 0 module | Status | Commit | Next task |
| --- | --- | --- | --- |
| 0.1 Repository setup | Completed | Existing baseline `4d9e397`, no new commit | 0.2 |
| 0.2 Repository structure | Completed | `a7168a8` | 0.3 |
| 0.3 Project instructions | Completed | `a8bb7ff` | 0.4 |
| 0.4 Planning and tracking | Completed | `490c0eb` | 0.5 |
| 0.5 Architecture and Git workflow | Completed | `490c0eb` | 1.1.1 |

## 0.1 Repository setup

- **Work.** Reused the existing GitHub clone, moved it to the project root, preserved the initial commit and created the initialization branch.
- **Verification.** Confirmed the project root, origin, clean working tree and matching branch tips at setup. Verified all 19 home repository backup files by hash and confirmed Git stopped recognizing the home directory as a repository.
- **Issues.** Windows denied a folder rename. The original home Git metadata remains disabled via a renamed HEAD file, with a separate verified backup.

## 0.2 Repository structure

- **Work.** Added [.gitignore](.gitignore) and [.env.example](.env.example). No local credentials are required.
- **Verification.** All 21 Git checks passed with direct path arguments. Git ignored 11 generated or sensitive paths and allowed 10 source, configuration and template paths.
- **Issues.** PowerShell introduced carriage returns in the first piped check. Direct arguments resolved this. The first push used the wrong GitHub account and returned 403. Retrying with the repository owner succeeded.

## 0.3 Project instructions

- **Work.** Preserved the original [README](README.md) description and documented the planned stack, architecture and project status. Added permanent instructions in AGENTS.md.
- **Verification.** Verified the original description, three README links, whitespace, local environment exclusion and branch tracking. The initialization branch and its remote-tracking reference both pointed to `a8bb7ff` at the start of Task 0.4.
- **Issues.** Git reported Windows line-ending conversion warnings. No outstanding blocker.

## 0.4 Planning and tracking

- **Work.** Mapped Phases 0 through 8 in ROADMAP.md and backfilled the Phase 0 records here.
- **Verification.** Checked phase and module numbering, completion criteria, local links, whitespace and recorded Git history. No runnable application exists yet.
- **Issues.** Commit recorded above.

## 0.5 Architecture and Git workflow

- **Work.** Added the [architecture guide](docs/architecture/overview.md) with three Mermaid diagrams and proposed schema ownership. Documented the [Git workflow](docs/git-workflow.md), linked the guides from README.md and refreshed session startup instructions.
- **Verification.** Checked repository layout, local links, whitespace, diagram block structure and ignore behavior. No application tests apply.
- **Issues.** Restored this log from the session snapshot after a write error. Diagram rendering still needs visual review. Schema ownership and asynchronous job handling are proposals.

## Updating this log

For each approved task, record phase, module, description, branch, implementation, checks and outcomes, known issues, commit when available and next task. Use Not Started, In Progress, Blocked or Completed. Keep the next task at the top current and add a new phase section when work begins.
