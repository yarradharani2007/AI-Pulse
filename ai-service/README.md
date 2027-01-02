# AI Pulse internal service

Python 3.12, FastAPI, LangGraph and local embeddings. See the [project](../README.md) and [design decisions](../docs/architecture/ai-service.md). Use one process on loopback. This API accepts trusted input and has no authentication. Do not expose it publicly.

## Windows quick start

From the repository root in PowerShell, enter the service. Skip creation if .venv already exists. A standalone Python 3.12 can also create the environment with `py -3.12 -m venv .venv`.

```powershell
Set-Location ai-service
uv python install 3.12 --no-bin
$python = uv python find --managed-python 3.12
& $python -m venv .venv
```

Install the pinned runtime packages, then start the service. The full development lock includes runtime and test packages. Install it instead for development.

```powershell
$v = '.\.venv\Scripts\python.exe'
& $v -m pip install --require-hashes -r requirements.txt
& $v -m pip check
& $v -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open [Swagger UI](http://127.0.0.1:8000/docs), [ReDoc](http://127.0.0.1:8000/redoc) or [OpenAPI JSON](http://127.0.0.1:8000/openapi.json). Documentation assets use a CDN. Stop with Ctrl+C. In-memory data disappears on restart, including automatic reload.

## Try the API

Run in a second PowerShell terminal. The first embedding operation downloads the public BGE small English model into ai-service/.venv/models. After caching, set HF_HUB_OFFLINE=1 in the server environment for offline model loading. RSS still requires internet access. No paid key is needed.

```powershell
$base = 'http://127.0.0.1:8000'
Invoke-RestMethod "$base/health"
function Invoke-PulsePost($route, $payload) {
    Invoke-RestMethod "$base/api/v1/$route" -Method Post -ContentType 'application/json' -Body ($payload | ConvertTo-Json -Depth 8)
}
$report = Invoke-PulsePost ingestion @{limit=2}
$report.failures
$report.stories | ForEach-Object { $_.article.title }
Invoke-PulsePost search @{query='language models';limit=3}
Invoke-PulsePost chat @{query='What happened in AI this week?';timezone='Asia/Kolkata'} | ConvertTo-Json -Depth 8
Invoke-PulsePost digests @{timezone='Asia/Kolkata'}
```

For a repeatable offline exercise, start a separate in-memory test process with EMBEDDING_MODE=fixture, then use this synthetic input. The example domain is a placeholder.

```powershell
$article = @{title='Orchid AI model release';description='Orchid is a test language model for local inference on laptops.';url='https://example.org/orchid';source='Fixture';published=[DateTime]::UtcNow.ToString('o')}
Invoke-PulsePost summaries $article
Invoke-PulsePost articles/process @{articles=@($article)}
Invoke-PulsePost chat @{query='Orchid today'}
Invoke-PulsePost chat @{query='Tell me more';previous_question='Orchid today'}
```

## HTTP contract for Spring Boot

GET /health returns status, service and version. This is process liveness. All other routes accept JSON POST under /api/v1. The generated OpenAPI schema defines field types and validation.

| Route | Input | Output |
| --- | --- | --- |
| ingestion | Optional sources array and 1-10 items per feed in limit, default 3 | stories and failures keyed by source, even for partial success |
| articles/process | articles array of 1-50 records | Indexed stories with article and brief |
| summaries | One article, optionally with content | Extractive summary, sources, scores, category, sufficient flag, token count when available |
| search | query, optional category, since, until and limit | Ranked story, passage and cosine score per result |
| chat | Search fields plus optional timezone and previous_question | status, answer and ordered citations with original URLs, dates and excerpts |
| digests | timezone and limit | Today's cited evidence in the same answer format |

Provide ISO timestamps with offsets. Search uses inclusive since and exclusive until. Default timezone is UTC. Chat statuses are ok, clarify and insufficient. Selection returns at most three citations. Clients must handle 422 for invalid input, 503 for service errors and empty results. Inspect failures even after HTTP 200. Treat every source string as untrusted plain text.

## Settings and cost

Process variables override ai-service/.env, which overrides the optional root .env, then defaults apply. See [service settings](.env.example). Copy [.env.example](../.env.example) only if no .env exists. Restart after changes. APP_NAME sets the title. APP_ENV accepts development, test, staging or production. Keep DEBUG=false. LOG_LEVEL controls application JSON events, separate from Uvicorn.

LLM_PROVIDER=mock selects local extractive ranking. Selecting openai requires an approved API key in OPENAI_API_KEY and an appropriate OPENAI_MODEL. That option sends excerpts and questions to the provider and may incur per-token charges for each new eligible summary and answer, including retries. Check account pricing and limits before use. The adapter times out at 20 seconds per request and allows two retries. No paid call is necessary. EMBEDDING_MODE=local runs FastEmbed. fixture uses hashed terms only for tests.

## Persistent local PostgreSQL

Prefer the [Compose walkthrough](../docs/TESTING.md). GET /health/live checks the process. GET /health/ready checks configured storage, returning 503 when unavailable. GET /health remains compatible. The Docker command below is an alternative. Do not run both on the same port.

For an empty local database using Docker, choose a free loopback port and set POSTGRES_PASSWORD securely in your shell before running these commands. Use a URL-safe value. These commands create a named database container and volume. The local role owns the schema. Provision a separate restricted runtime role before deployment.

```powershell
if (!$env:POSTGRES_PASSWORD) { throw 'Set POSTGRES_PASSWORD first' }
docker run -d --name pulse-db -e POSTGRES_PASSWORD -p 127.0.0.1:55432:5432 -v pulse-data:/var/lib/postgresql/data pgvector/pgvector:pg16
docker exec pulse-db pg_isready -U postgres
```

Once PostgreSQL accepts connections, in the same shell from ai-service run the migration then start the server.

```powershell
$env:DATABASE_URL = "postgresql://postgres:$($env:POSTGRES_PASSWORD)@127.0.0.1:55432/postgres"
& $v -m app.store
& $v -m uvicorn app.main:app
```

Stop the database with `docker stop pulse-db` and resume with `docker start pulse-db`. The migration requires permission to enable vector. Omitting DATABASE_URL selects volatile memory in development.

## Tests and dependency updates

```powershell
& $v -m pip install --require-hashes -r requirements-dev.txt
& $v -m pytest -q
```

Two tests opt in separately. PULSE_LIVE=1 fetches public feeds. PULSE_TEST_DSN must point to a disposable PostgreSQL database with no content schema. The test creates data and leaves it in that database. Use a fresh database each run. Both tests use local embeddings and mock selection. Set those variables in the test process and rerun Pytest. Never point tests at shared or production data.

After changing direct dependencies, regenerate both files from ai-service on Python 3.12 and review pins before installation.

```powershell
uv pip compile pyproject.toml --python $v --generate-hashes --no-emit-index-url -o requirements.txt
uv pip compile pyproject.toml --python $v --generate-hashes --no-emit-index-url --extra dev -c requirements.txt -o requirements-dev.txt
```

These locks were resolved for Windows. Validate dependencies for other platforms before deploying.
