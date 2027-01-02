# AI foundation verification

Use PowerShell at the repository root with Docker Desktop and the [Python environment](../ai-service/README.md). Set AI_DB_PASSWORD in your shell using a private URL-safe value. Reuse the same password with an existing volume. The development role is a local bootstrap role only.

```powershell
if (!$env:AI_DB_PASSWORD) { throw 'Set AI_DB_PASSWORD first' }
docker compose -f infrastructure/compose.dev.yml up -d --wait
$port = (docker compose -f infrastructure/compose.dev.yml port ai-db 5432).Split(':')[-1]
$env:DATABASE_URL = "postgresql://pulse_ai:$($env:AI_DB_PASSWORD)@127.0.0.1:$port/ai_pulse_ai"
Set-Location ai-service
$v = '.\.venv\Scripts\python.exe'
& $v -m pip install --require-hashes -r requirements-dev.txt
& $v -m app.store
& $v -m uvicorn app.main:app --host 127.0.0.1
```

From another terminal, check /health/live and /health/ready with Invoke-RestMethod against http://127.0.0.1:8000. Stop Uvicorn with Ctrl+C. From ai-service run the following checks.

```powershell
& $v -m pip check
& $v -m pytest -q --tb=short
& $v -m ruff check app tests
& $v -m mypy --follow-imports=silent app/api/health.py app/core/config.py
docker compose -f ../infrastructure/compose.dev.yml stop
```

Default tests skip three opt-in integrations. PULSE_PROBE_DSN requires a fresh empty pgvector-capable database without the extension. It runs the SQL migration after verifying 503. PULSE_TEST_DSN must point to another disposable empty database for embedding tests. Never use existing data. PULSE_LIVE=1 enables network RSS tests. No paid model is required.
