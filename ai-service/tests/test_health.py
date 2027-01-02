import os

import httpx
import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app
from app.store import Store


def configured(dsn=None):
    return Settings(
        _env_file=None,
        app_env="test",
        llm_provider="mock",
        embedding_mode="fixture",
        database_url=dsn,
        debug=False,
    )


@pytest.mark.anyio
@pytest.mark.parametrize("anyio_backend", ["asyncio"])
@pytest.mark.parametrize(
    "dsn,expected",
    [(None, 200), ("postgresql://example:private@127.0.0.1:1/test", 503)],
)
async def test_probes(anyio_backend, dsn, expected):
    transport = httpx.ASGITransport(app=create_app(configured(dsn)))
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        assert (await c.get("/health/live")).json()["status"] == "alive"
        response = await c.get("/health/ready")
        assert response.status_code == expected
        assert "private" not in response.text


def test_precedence(tmp_path, monkeypatch):
    files = [tmp_path / "root", tmp_path / "service"]
    for f in files:
        f.write_text("APP_NAME=" + f.name)
    monkeypatch.delenv("APP_NAME", raising=False)
    assert Settings(_env_file=tuple(files)).app_name == "service"
    monkeypatch.setenv("APP_NAME", "process")
    assert Settings(_env_file=tuple(files)).app_name == "process"


@pytest.mark.skipif(
    not os.getenv("PULSE_PROBE_DSN"), reason="needs fresh pgvector database"
)
def test_database_probe():
    settings = configured(os.environ["PULSE_PROBE_DSN"])
    with TestClient(create_app(settings)) as c:
        before = c.get("/health/ready")
        assert before.status_code == 503
        assert before.json()["checks"]["pgvector"] == "missing"
        Store(settings).migrate()
        assert c.get("/health/ready").status_code == 200
