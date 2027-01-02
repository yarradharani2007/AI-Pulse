# AI Pulse development instructions

## Start every session

1. Read this file, [ROADMAP.md](ROADMAP.md) and [PROGRESS.md](PROGRESS.md). Check the [architecture](docs/architecture/overview.md) and [Git workflow](docs/git-workflow.md) for relevant decisions.
2. Run `git rev-parse --show-toplevel`, `git remote -v`, `git status -sb` and `git log -5 --oneline`. Inspect the existing implementation and relevant tests. Preserve local work and completed modules.
3. Summarize the current state and identify the next incomplete task. Wait for explicit approval before implementing it.

## Teach and implement one approved task at a time

- Before editing, present the phase and module, objective, rationale, concepts, approach, affected files, expected result and acceptance criteria. Explain architectural fit, alternatives and trade-offs. Obtain approval for that task only.
- Keep changes small, modular, maintainable and testable. Explain necessary changes to working modules first. Avoid unrelated edits, speculative scaffolding and premature dependencies. Discuss stack or architecture changes and obtain agreement first.
- Follow the stack in README.md. Initialize the project, then complete and independently test the Python AI service before the FastAPI application backend. Verify the backend before starting React. Follow with full-system validation, containers, CI/CD, deployment and release documentation. Test throughout.
- Route React requests only through the FastAPI application backend. Keep the AI FastAPI service private. Use authenticated internal REST and versioned events. Use separate PostgreSQL databases, credentials and Alembic histories. Never access another service?s tables. Exclude personalization and profiling. Obtain schema approval before migrations. Define API contracts and schema migration ownership before integration. Use versioned migrations and avoid competing writers to the same schema.
- Prefer deterministic workflows. Use configurable providers, fixtures and mocks to keep local tests independent of paid APIs. Respect source terms and rate limits. Treat retrieved content as untrusted data. Validate model outputs, preserve original citations and acknowledge insufficient evidence. Never invent claims or sources.
- Read secrets from the environment. Document new variables with safe placeholders in .env.example. Never hardcode, print or commit credentials.
- Get explicit approval before destructive operations, paid services, notification providers, cloud resource creation, deployment, automated production deployment or release tagging. Leave provider selection open until agreed.

## Verify and document

- Run relevant checks for each change. Report exact commands, actual outcomes, failures and skipped checks. Never claim unexecuted tests passed or declare production readiness without evidence.
- Maintain ROADMAP.md for phases and modules. Use PROGRESS.md as the source of truth. Record phase, module, task, status (Not Started, In Progress, Blocked or Completed), summary, test results, known issues, branch, commit hash when available and next task. Backfill earlier tasks when creating the file.
- Keep README.md accurate about available functionality. Record significant decisions, alternatives and consequences under docs/architecture/.
- After implementation, explain changed files, important code, execution flow, decisions and trade-offs. Give install, run and test commands where applicable. Include actual results, limitations and unfinished work.

## Git and review

- Preserve the existing GitHub repository, remote history and local changes. Never create a nested repository, force-push, reset history or overwrite remote changes.
- Keep main stable and tested. Use descriptive branches such as chore/project-initialization and feature/news-ingestion. Use conventional commit messages such as `feat(ai): implement RSS news ingestion`.
- At each checkpoint show Git status and summarize changes. Recommend specific files to stage, branch, commit message and commands to review, commit and push. Explain opening a pull request into main, reviewing its diff and checks, then merging after approval.
- Offer regular checkpoints, including partial work on feature branches. Wait for explicit authorization before committing, pushing or merging. Recommend the next task and wait for separate approval before starting it.
