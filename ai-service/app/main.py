"""Internal service. Run a single worker on a trusted private network."""

from contextlib import asynccontextmanager
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import Field, model_validator

from app.agent import build_agent
from app.core.config import Settings
from app.core.logging import configure, log
from app.feeds import FEEDS, Collector
from app.models import Answer, Article, Chat, Hit, Input, Search, Story, Summary
from app.processing import group, normalize
from app.provider import MockProvider, OpenAIProvider, summarize
from app.store import Store


class Batch(Input):
    articles: list[Article] = Field(min_length=1, max_length=50)


class Ingestion(Input):
    sources: list[str] = Field(
        default_factory=lambda: list(FEEDS), min_length=1, max_length=4
    )
    limit: int = Field(default=3, ge=1, le=10)

    @model_validator(mode="after")
    def check_sources(self):
        if set(self.sources) - FEEDS.keys():
            raise ValueError("unknown source")
        return self


class Report(Input):
    stories: list[Story]
    failures: dict[str, str] = Field(default_factory=dict)


class Digest(Input):
    timezone: str = Field(default="UTC", max_length=64)
    limit: int = Field(default=5, ge=1, le=20)


def index(items, store, provider):
    stories = []
    for batch in group(items):
        with store.lock:
            item = batch[0]
            story = store.existing(item)
            new = story is None
            if new:
                story = Story(article=item, brief=summarize(item, provider))
            links = [a.url for a in batch if a.url not in story.brief.sources]
            if new or links:
                story.brief.sources.extend(links)
                store.save(story, metadata_only=not new)
            stories.append(story)
    return stories


def create_app(settings):
    configure(settings)
    store = Store(settings)
    provider = (
        OpenAIProvider(settings)
        if settings.llm_provider == "openai"
        else MockProvider()
    )
    agent = build_agent(store, provider)

    @asynccontextmanager
    async def lifespan(app):
        log.info("startup")
        with httpx.Client(
            timeout=httpx.Timeout(12, connect=5),
            headers={"User-Agent": "AI-Pulse/0.1 (feed reader)"},
        ) as client:
            app.state.collector = Collector(client)
            try:
                yield
            finally:
                log.info("shutdown")

    api = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        debug=settings.debug,
        lifespan=lifespan,
    )

    @api.exception_handler(RequestValidationError)
    async def invalid(request, error):
        return JSONResponse(
            status_code=422,
            content={
                "detail": [{"loc": e["loc"], "type": e["type"]} for e in error.errors()]
            },
        )

    @api.exception_handler(Exception)
    async def failure(request, error):
        log.error("request_failed", exc_info=error)
        return JSONResponse(
            status_code=503, content={"detail": "Service temporarily unavailable"}
        )

    @api.get("/health")
    def health() -> dict[str, str]:
        """Process liveness only."""
        return {
            "status": "healthy",
            "service": "ai-pulse-ai-service",
            "version": api.version,
        }

    @api.post("/api/v1/ingestion")
    def ingest(body: Ingestion, request: Request) -> Report:
        """Fetch selected public feeds, normalize, summarize and index synchronously."""
        articles, failures = request.app.state.collector.collect(
            body.sources, body.limit
        )
        return Report(stories=index(articles, store, provider), failures=failures)

    @api.post("/api/v1/articles/process")
    def process(body: Batch) -> Report:
        """Index a batch supplied by a trusted internal caller."""
        return Report(stories=index(body.articles, store, provider))

    @api.post("/api/v1/summaries")
    def summary(body: Article) -> Summary:
        article = normalize(body)
        if not article:
            raise HTTPException(422, "Missing title")
        return summarize(article, provider)

    @api.post("/api/v1/search")
    def search(body: Search) -> list[Hit]:
        return store.search(body)

    @api.post("/api/v1/chat")
    def chat(body: Chat) -> Answer:
        try:
            ZoneInfo(body.timezone)
        except (ValueError, ZoneInfoNotFoundError):
            raise HTTPException(422, "Invalid time zone")
        return agent.invoke({"request": body})["result"]

    @api.post("/api/v1/digests")
    def digest(body: Digest) -> Answer:
        """Today's ranked evidence in the reader's local time."""
        return chat(
            Chat(query="AI news today", timezone=body.timezone, limit=body.limit)
        )

    return api


settings = Settings()
app = create_app(settings)
