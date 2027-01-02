# Architecture decisions

## 2027-01-02 - Revised Module 1.1

- Two Python 3.12 FastAPI services allow independent AI dependencies and isolate user records. This supersedes the earlier Java proposal. Independent databases add operational cost but keep migrations separate. No personalized ranking or behavioral profiling.
- Preserve existing /api/v1 AI routes on loopback for now. Move to authenticated /internal/v1 contracts before integrating the backend. No public AI access.
- Keep the existing content migration for local verification. SQLAlchemy, Alembic and normalized tables require Module 1.2 design approval. No automatic schema changes during startup.
- Serve liveness without I/O. Readiness checks storage availability using a bounded Psycopg probe in FastAPI's thread pool for compatibility with Windows. It checks extension and table presence, not write access, model downloads or external feeds. Development memory mode needs no database.
- Service configuration overrides legacy root settings. Process variables take precedence. Use the dedicated service template for new installations.
- Root ROADMAP.md and PROGRESS.md remain authoritative to avoid duplicate logs. Previous phase labels in history refer to the earlier plan.
