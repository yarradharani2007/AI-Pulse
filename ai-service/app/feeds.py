"""Allowlisted feeds only. Never fetch URLs supplied by users or articles."""

import calendar
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from threading import Lock

import feedparser
import httpx
from pydantic import ValidationError

from app.core.logging import log
from app.models import Article

FEEDS = {
    "OpenAI": "https://openai.com/news/rss.xml",
    "Google AI": "https://blog.google/innovation-and-ai/technology/ai/rss/",
    "Hugging Face": "https://huggingface.co/blog/feed.xml",
    "arXiv": "https://rss.arxiv.org/rss/cs.AI",
}


def parse_feed(name, data, limit):
    feed = feedparser.parse(data)
    if not feed.entries and (feed.bozo or not feed.version):
        raise ValueError("invalid feed")
    articles = []
    for row in feed.entries:
        published = row.get("published_parsed")
        if not published:
            continue
        try:
            articles.append(
                Article(
                    title=row.title,
                    url=row.link,
                    source=name,
                    published=datetime.fromtimestamp(calendar.timegm(published), UTC),
                    description=row.get("summary", "")[:20000],
                    content=" ".join(c.value for c in row.get("content", []))[:50000],
                )
            )
        except (ValidationError, AttributeError, ValueError, OverflowError):
            continue
        if len(articles) == limit:
            break
    if feed.entries and not articles:
        raise ValueError("no valid dated items")
    return articles


class Collector:
    def __init__(self, client, interval=300):
        self.client = client
        self.interval = interval
        self.next_request = {}
        self.lock = Lock()

    def fetch(self, name, limit):
        with self.lock:
            now = time.monotonic()
            if now < self.next_request.get(name, 0):
                return [], "cooldown"
            self.next_request[name] = now + self.interval
        try:
            for attempt in range(3):
                try:
                    with self.client.stream("GET", FEEDS[name]) as response:
                        if response.status_code == 429:
                            retry = response.headers.get("retry-after", "")
                            delay = int(retry) if retry.isdigit() else 3600
                            with self.lock:
                                self.next_request[name] = time.monotonic() + max(
                                    delay, self.interval
                                )
                            return [], "rate limited"
                        response.raise_for_status()
                        body = bytearray()
                        for chunk in response.iter_bytes():
                            body.extend(chunk)
                            if len(body) > 4_000_000:
                                raise ValueError("oversize feed")
                    return parse_feed(name, bytes(body), limit), None
                except (httpx.TransportError, httpx.HTTPStatusError) as exc:
                    if attempt == 2 or (
                        isinstance(exc, httpx.HTTPStatusError)
                        and exc.response.status_code < 500
                    ):
                        raise
                    time.sleep(2**attempt)
        except Exception:  # noqa: BLE001 - isolate malformed third-party feeds
            log.exception("source_failed")
            return [], "unavailable or invalid feed"

    def collect(self, sources, limit):
        articles, failures = [], {}
        with ThreadPoolExecutor(max_workers=4) as pool:
            jobs = {name: pool.submit(self.fetch, name, limit) for name in set(sources)}
            for name, job in jobs.items():
                rows, error = job.result()
                articles.extend(rows)
                if error:
                    failures[name] = error
        return articles, failures
