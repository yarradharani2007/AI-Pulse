"""Low-cost probes. Never initialize an embedding model or contact a provider."""

import psycopg
from fastapi import APIRouter, Response

from app.core.config import Settings


def database_checks(dsn: str) -> dict[str, str]:
    try:
        with psycopg.connect(
            dsn, connect_timeout=2, options="-c statement_timeout=1500"
        ) as db:
            row = db.execute("""
                SELECT EXISTS (SELECT FROM pg_extension WHERE extname='vector'),
                       to_regclass('content.stories') IS NOT NULL
                       AND to_regclass('content.chunks') IS NOT NULL
            """).fetchone()
            if row:
                return {
                    "database": "available",
                    "pgvector": "available" if row[0] else "missing",
                    "storage": "available" if row[1] else "missing",
                }
    except (psycopg.Error, ValueError):
        pass
    return {"database": "unavailable"}


def health_router(settings: Settings, version: str) -> APIRouter:
    router = APIRouter(tags=["health"])
    identity = {"service": "ai-pulse-ai-service", "version": version}

    @router.get("/health")
    async def health() -> dict[str, str]:
        return {**identity, "status": "healthy"}

    @router.get("/health/live")
    async def live() -> dict[str, str]:
        return {**identity, "status": "alive"}

    @router.get(
        "/health/ready", responses={503: {"description": "Storage unavailable"}}
    )
    def ready(response: Response) -> dict[str, object]:
        # FastAPI dispatches this synchronous Psycopg probe to its thread pool.
        checks = (
            database_checks(settings.database_url.get_secret_value())
            if settings.database_url
            else {"memory": "available"}
        )
        ok = all(value == "available" for value in checks.values())
        if not ok:
            response.status_code = 503
        return {**identity, "status": "ready" if ok else "not_ready", "checks": checks}

    return router
