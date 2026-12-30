# AI Pulse AI service

Internal Python service for [AI Pulse](../README.md). This checkout contains the package foundation. The HTTP server and endpoints are scheduled for later tasks.

## Local setup on Windows

Start in the repository root and run `Set-Location ai-service`. The commands below assume PowerShell and use the virtual environment directly, so activation is optional.

For a fresh checkout with uv available, run the following once. Skip these steps if the environment already exists. If you already have a standalone Python 3.12 interpreter, you can use `py -3.12 -m venv .venv` instead.

```powershell
uv python install 3.12 --no-bin
$python = uv python find --managed-python 3.12
& $python -m venv .venv
```

## Verify the checkout

```powershell
.\.venv\Scripts\python.exe -c "import sys, app; assert sys.version_info[:2] == (3, 12); print(app.__file__)"
.\.venv\Scripts\python.exe -m pip check
```

The import should resolve to this directory's app/__init__.py. Python includes the current directory on its import path for this command. Run the service from this directory. No editable installation, credentials or third-party runtime packages are required at this stage.

## Dependency policy

Use pyproject.toml for project metadata and direct dependencies. The project name identifies the service, while `app` is the Python import name. The supported range includes Python 3.12 patch releases. This application runs from source, so there is no package build step.

Add runtime requirements to `project.dependencies` when a feature needs them. Once the first dependency is added, use uv to resolve direct and transitive versions and pip to install the reviewed, hash-checked result. Run the following from ai-service with Python 3.12 on the target platform.

```powershell
uv pip compile pyproject.toml --python .\.venv\Scripts\python.exe --generate-hashes -o requirements.txt
.\.venv\Scripts\python.exe -m pip install --require-hashes -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

Commit the generated requirements.txt alongside pyproject.toml. Regenerate it after dependency changes and review version changes before installation. Use the committed file for fresh installations. Validate resolution for each deployment platform before reuse. There is no lock file yet because the dependency list is empty.

When tests arrive, declare test tools separately in the dev extra under project.optional-dependencies. Compile the combined development environment with the same command plus `--extra dev`, using requirements-dev.txt as the output and requirements.txt as a constraint via `-c requirements.txt`. Keep test tools out of the runtime installation.
