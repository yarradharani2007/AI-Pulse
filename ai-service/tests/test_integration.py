"""Opt in with a disposable, empty PostgreSQL database. Never use a shared DSN."""

import os

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app
from app.store import Store
from tests.test_service import example


@pytest.mark.skipif(
    not os.getenv("PULSE_TEST_DSN"), reason="requires disposable pgvector"
)
def test_postgres_and_embeddings():
    settings = Settings(
        _env_file=None,
        app_env="test",
        llm_provider="mock",
        embedding_mode="local",
        database_url=os.environ["PULSE_TEST_DSN"],
    )
    store = Store(settings)
    with store.connect() as db:
        assert db.execute("SELECT to_regnamespace('content')").fetchone()[0] is None
    store.migrate()
    store.migrate()
    one = example(
        title="Neural network identifies lung disease",
        description="The medical AI system detects pneumonia using hospital radiographs.",
    )
    two = example(title="Orchid AI model for coding", url="https://example.org/coding")
    with TestClient(create_app(settings)) as c:
        for _ in range(2):
            r = c.post("/api/v1/articles/process", json={"articles": [one, two]})
            assert len(r.json()["stories"]) == 2
    with store.connect() as db:
        assert db.execute("select count(*) from content.chunks").fetchone()[0] == 2
    with TestClient(create_app(settings)) as c:
        hits = c.post(
            "/api/v1/search", json={"query": "diagnosis from chest X-rays"}
        ).json()
        assert hits[0]["story"]["article"]["url"] == one["url"]
        answer = c.post("/api/v1/chat", json={"query": "pneumonia today"}).json()
        assert answer["citations"][0]["urls"][0] == one["url"]
        assert not c.post(
            "/api/v1/search", json={"query": "AI", "since": "2099-01-01T00:00:00Z"}
        ).json()


@pytest.mark.skipif(
    os.getenv("PULSE_LIVE") != "1", reason="requires network and local model"
)
def test_live_feeds():
    settings = Settings(
        _env_file=None,
        app_env="test",
        database_url=None,
        embedding_mode="local",
        llm_provider="mock",
    )
    with TestClient(create_app(settings)) as c:
        result = c.post("/api/v1/ingestion", json={"limit": 2}).json()
        sources = {s["article"]["source"] for s in result["stories"]}
        print("Live sources:", sorted(sources), "failures:", result["failures"])
        assert len(sources) >= 2
        assert c.post("/api/v1/chat", json={"query": "AI news"}).json()["citations"]
