"""Local and PostgreSQL implementations share ranking and publication filters."""

import hashlib
import math
import os
from pathlib import Path
from threading import RLock

import psycopg
from psycopg.types.json import Jsonb

from app.models import Hit, Story
from app.processing import related, terms

ROOT = Path(__file__).resolve().parents[1]


class Encoder:
    def __init__(self, mode):
        self.name = "fixture" if mode == "fixture" else "BAAI/bge-small-en-v1.5"
        self.model = None

    def encode(self, texts, query=False):
        if self.name == "fixture":
            vectors = []
            for text in texts:
                vector = [0.0] * 384
                for term in terms(text):
                    vector[
                        int(hashlib.sha256(term.encode()).hexdigest(), 16) % 384
                    ] += 1
                norm = math.sqrt(sum(x * x for x in vector)) or 1
                vectors.append([x / norm for x in vector])
            return vectors
        if self.model is None:
            from fastembed import TextEmbedding

            self.model = TextEmbedding(
                self.name,
                cache_dir=str(ROOT / ".venv/models"),
                threads=2,
                local_files_only=os.getenv("HF_HUB_OFFLINE") == "1",
            )
        embed = self.model.query_embed if query else self.model.passage_embed
        return [v.tolist() for v in embed(texts)]


def chunks(article):
    words = (article.content or article.description).split()
    return [
        article.title + " - " + " ".join(words[i : i + 180])
        for i in range(0, max(1, len(words) - 30), 150)
    ]


class Store:
    def __init__(self, settings):
        self.dsn = (
            settings.database_url.get_secret_value() if settings.database_url else None
        )
        self.encoder = Encoder(settings.embedding_mode)
        self.memory = {}
        self.lock = RLock()

    def connect(self):
        return psycopg.connect(
            self.dsn, connect_timeout=5, options="-c statement_timeout=15000"
        )

    def migrate(self):
        if not self.dsn:
            raise ValueError("Set DATABASE_URL to migrate")
        with self.connect() as db:
            db.execute(
                (ROOT / "migrations/001_content.sql").read_text(encoding="utf-8-sig")
            )

    def existing(self, article):
        if not self.dsn:
            candidates = (s for s, _ in self.memory.values())
        else:
            with self.connect() as db:
                rows = db.execute(
                    """SELECT payload FROM content.stories WHERE model=%s AND
                    (url=%s OR published BETWEEN %s::timestamptz - interval '6 days'
                    AND %s::timestamptz + interval '6 days') ORDER BY (url=%s) DESC""",
                    (
                        self.encoder.name,
                        str(article.url),
                        article.published,
                        article.published,
                        str(article.url),
                    ),
                ).fetchall()
            candidates = (Story.model_validate(r[0]) for r in rows)
        return next(
            (
                s
                for s in candidates
                if article.url in s.brief.sources or related(article, s.article)
            ),
            None,
        )

    def save(self, story, metadata_only=False):
        article = story.article
        key = str(article.url)
        if not metadata_only:
            parts = chunks(article)
            pairs = list(zip(parts, self.encoder.encode(parts), strict=True))
        if not self.dsn:
            self.memory[key] = story, self.memory[key][1] if metadata_only else pairs
            return
        with self.connect() as db:
            db.execute(
                """INSERT INTO content.stories VALUES (%s,%s,%s,%s,%s)
                        ON CONFLICT (url) DO UPDATE SET payload=excluded.payload,
                        category=excluded.category, published=excluded.published, model=excluded.model""",
                (
                    key,
                    article.published,
                    story.brief.category,
                    self.encoder.name,
                    Jsonb(story.model_dump(mode="json")),
                ),
            )
            if not metadata_only:
                db.execute("DELETE FROM content.chunks WHERE url=%s", (key,))
                with db.cursor() as cur:
                    cur.executemany(
                        "INSERT INTO content.chunks VALUES (%s,%s,%s,%s::vector)",
                        [(key, i, p, str(v)) for i, (p, v) in enumerate(pairs)],
                    )

    def search(self, request):
        with self.lock:
            vector = self.encoder.encode([request.query], query=True)[0]
            if self.dsn:
                with self.connect() as db:
                    rows = db.execute(
                        """
                        SELECT s.payload, c.passage, 1 - (c.embedding <=> %(v)s::vector) AS score
                        FROM content.stories s JOIN content.chunks c USING (url)
                        WHERE s.model=%(model)s AND (%(cat)s::text IS NULL OR category=%(cat)s)
                        AND (%(start)s::timestamptz IS NULL OR published >= %(start)s)
                        AND (%(stop)s::timestamptz IS NULL OR published < %(stop)s)
                        ORDER BY score DESC LIMIT 200""",
                        {
                            "v": str(vector),
                            "model": self.encoder.name,
                            "cat": request.category,
                            "start": request.since,
                            "stop": request.until,
                        },
                    ).fetchall()
                rows = [(Story.model_validate(s), p, score) for s, p, score in rows]
            else:
                rows = [
                    (story, passage, sum(x * y for x, y in zip(v, vector)))
                    for story, pairs in self.memory.values()
                    if (
                        not request.category or story.brief.category == request.category
                    )
                    and (not request.since or story.article.published >= request.since)
                    and (not request.until or story.article.published < request.until)
                    for passage, v in pairs
                ]
        best = {}
        for story, passage, score in rows:
            url = str(story.article.url)
            if math.isfinite(score) and (url not in best or best[url].score < score):
                best[url] = Hit(story=story, passage=passage, score=score)
        return sorted(best.values(), key=lambda h: h.score, reverse=True)[
            : request.limit
        ]


if __name__ == "__main__":
    from app.core.config import Settings

    Store(Settings()).migrate()
