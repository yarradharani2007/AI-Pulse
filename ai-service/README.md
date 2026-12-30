# AI Pulse AI service

Internal Python service for [AI Pulse](../README.md). FastAPI serves documentation and an OpenAPI schema. Business endpoints are planned.

## Local setup on Windows

Start in the repository root and run `Set-Location ai-service`. The commands below assume PowerShell and use the virtual environment directly, so activation is optional.

For a fresh checkout with uv available, run the following once. Skip these steps if the environment already exists. If you already have a standalone Python 3.12 interpreter, you can use `py -3.12 -m venv .venv` instead.

```powershell
uv python install 3.12 --no-bin
$python = uv python find --managed-python 3.12
& $python -m venv .venv
```

## Install and run

From ai-service, use the committed dependency versions and start the development server on loopback.

```powershell
.\.venv\Scripts\python.exe -m pip install --require-hashes -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Uvicorn imports the app object from app/main.py. In another PowerShell terminal, check the responses while the server is running.

```powershell
foreach ($path in '/docs','/redoc','/openapi.json') {
    (Invoke-WebRequest -UseBasicParsing "http://127.0.0.1:8000$path").StatusCode
}
```

Expect 200 for each. Open [Swagger UI](http://127.0.0.1:8000/docs) or [ReDoc](http://127.0.0.1:8000/redoc) in a browser. Interactive rendering needs network access to the default documentation assets. The schema has no application routes yet. Requests to / and /health return 404 at this stage. Stop the server with Ctrl+C.

## Verify the checkout

```powershell
.\.venv\Scripts\python.exe -c "import sys, app; assert sys.version_info[:2] == (3, 12); print(app.__file__)"
.\.venv\Scripts\python.exe -m pip check
```

The import should resolve to this directory's app/__init__.py. Python includes the current directory on its import path for this command. Run the service from this directory. No editable installation or credentials are required.

## Configuration

Defaults work without credentials or a file. At startup, process environment variables take precedence over the repository root .env file, which takes precedence over defaults. The path is resolved from app/core/config.py. Restart the server after changes.

| Variable | Default | Accepted values |
| --- | --- | --- |
| APP_NAME | AI Pulse AI Service | Nonblank title shown in OpenAPI |
| APP_ENV | development | development, test, staging, production |
| DEBUG | false | Boolean. Keep false outside local debugging. Production rejects true. |
| LOG_LEVEL | INFO | DEBUG, INFO, WARNING, ERROR, CRITICAL. Validated now, applied in Task 1.1.5. |

To customize local settings, copy [the template](../.env.example) to the repository root as .env only if the file does not already exist. Keep it out of Git. Unrelated file keys are ignored so other services can share the file. The API version stays fixed for this release.

From ai-service, verify the resolved title and environment without printing the contents of the file.

```powershell
.\.venv\Scripts\python.exe -c "from app.main import app, settings; print(app.title, settings.app_env)"
```

## Dependency policy

Use pyproject.toml for project metadata and direct dependencies. The project name identifies the service, while `app` is the Python import name. The supported range includes Python 3.12 patch releases. This application runs from source, so there is no package build step.

Add runtime requirements to `project.dependencies` when a feature needs them. When dependencies change, use uv to resolve direct and transitive versions and pip to install the reviewed, hash-checked result. Run the following from ai-service with Python 3.12 on the target platform.

```powershell
uv pip compile pyproject.toml --python .\.venv\Scripts\python.exe --generate-hashes -o requirements.txt
.\.venv\Scripts\python.exe -m pip install --require-hashes -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

Commit the generated requirements.txt alongside pyproject.toml. Regenerate it after dependency changes and review version changes before installation. Use the committed file for fresh installations. Validate resolution for each deployment platform before reuse.

When tests arrive, declare test tools separately in the dev extra under project.optional-dependencies. Compile the combined development environment with the same command plus `--extra dev`, using requirements-dev.txt as the output and requirements.txt as a constraint via `-c requirements.txt`. Keep test tools out of the runtime installation.
