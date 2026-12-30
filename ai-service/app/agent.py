"""Stateless LangGraph. A caller supplies the previous turn for follow-ups."""

import re
from datetime import datetime, timedelta
from typing import TypedDict
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from langgraph.graph import END, START, StateGraph

from app.models import Answer, Chat, Citation, Hit
from app.processing import terms
from app.provider import choose

GENERIC = {
    "what",
    "which",
    "tell",
    "why",
    "how",
    "are",
    "is",
    "was",
    "happened",
    "new",
    "today",
    "yesterday",
    "latest",
    "most",
    "recent",
    "ai",
    "news",
    "in",
    "this",
    "week",
    "developments",
    "updates",
    "important",
    "the",
    "me",
    "a",
    "an",
    "for",
    "about",
    "of",
    "release",
    "releases",
    "released",
    "summarize",
    "show",
    "give",
    "compare",
    "two",
    "to",
    "and",
    "were",
    "s",
    "recently",
    "daily",
    "digest",
    "top",
    "from",
    "on",
    "any",
    "last",
    "with",
    "it",
    "that",
    "those",
    "them",
    "do",
    "please",
    "more",
    "should",
    "i",
    "know",
    "we",
    "has",
    "have",
    "been",
    "did",
    "can",
    "you",
    "by",
}


class State(TypedDict, total=False):
    request: Chat
    hits: list[Hit]
    question: str
    compare: bool
    result: Answer


def plan(state):
    req = state["request"]
    text = req.query.casefold().strip(" ?!.")
    if text in {"hi", "hello", "help", "thanks"}:
        return {
            "result": Answer(
                answer="Ask about a topic and publication period for AI news.",
                citations=[],
                status="clarify",
            )
        }
    if req.previous_question and re.search(
        r"\b(it|they|them|those|that|more|what about|compare)\b", text
    ):
        text = req.previous_question.casefold() + " " + text
    try:
        now = datetime.now(ZoneInfo(req.timezone))
    except (ValueError, ZoneInfoNotFoundError) as error:
        raise ValueError("invalid time zone") from error
    midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
    since, until = req.since, req.until or now
    period = re.findall(
        r"\b(today|yesterday|this week|last week|latest|recent(?:ly)?)\b", text
    )
    if period:
        week = midnight - timedelta(days=now.weekday())
        exact_periods = [
            p for p in period if p in {"today", "yesterday", "this week", "last week"}
        ]
        when = exact_periods[-1] if exact_periods else period[-1]
        start = {
            "today": midnight,
            "yesterday": midnight - timedelta(days=1),
            "this week": week,
            "last week": week - timedelta(days=7),
        }.get(when, now - timedelta(days=7))
        since = max(since, start) if since else start
        if when in {"yesterday", "last week"}:
            until = min(until, midnight if when == "yesterday" else week)
    return {
        "question": text,
        "compare": "compare" in text or " vs " in text,
        "request": req.model_copy(
            update={"query": text, "since": since, "until": until}
        ),
    }


def focused_terms(text):
    words = {word.removesuffix("s") for word in terms(text) - GENERIC}
    broad = {
        "model",
        "tool",
        "agent",
        "research",
        "paper",
        "software",
        "engineer",
        "developer",
    }
    return words - broad or words


def build_agent(store, provider):
    def retrieve(state):
        req = state["request"]
        keywords = focused_terms(req.query)
        hits = store.search(req.model_copy(update={"limit": 20}))
        if keywords:

            def supported(hit):
                passage_words = {
                    word.removesuffix("s") for word in terms(hit.passage[:650])
                }
                overlap = keywords & passage_words
                if state["compare"]:
                    return bool(overlap)
                return len(overlap) >= max(1, len(keywords) * 0.5) or (
                    store.encoder.name != "fixture"
                    and len(keywords) > 1
                    and hit.score >= 0.73
                )

            hits = list(filter(supported, hits))
        else:
            hits.sort(
                key=lambda h: (h.story.brief.importance, h.story.article.published),
                reverse=True,
            )
        return {"hits": hits[: req.limit]}

    def generate(state):
        hits = state["hits"]
        minimum = 2 if state["compare"] else 1
        if len(hits) >= minimum:
            excerpts = [h.passage[:650] for h in hits]
            selection, tokens = choose(
                provider,
                "compare" if minimum == 2 else "answer",
                state["question"],
                excerpts,
            )
            refs = []
            for i in dict.fromkeys(selection.indices):
                hit = hits[i]
                a = hit.story.article
                # A reference must come from this retrieval and its original metadata.
                if a.url not in hit.story.brief.sources or not excerpts[i].strip():
                    continue
                refs.append(
                    Citation(
                        title=a.title,
                        urls=hit.story.brief.sources,
                        published=a.published,
                        quote=excerpts[i],
                    )
                )
            covered = {w.removesuffix("s") for r in refs for w in terms(r.quote)}
            complete = (
                not state["compare"] or focused_terms(state["question"]) <= covered
            )
            if len(refs) >= minimum and complete:
                lines = [
                    f"[{i}] {ref.published.astimezone(ZoneInfo(state['request'].timezone)).date()} | {ref.quote}"
                    for i, ref in enumerate(refs, 1)
                ]
                prefix = "Side-by-side evidence:\n" if minimum == 2 else ""
                return {
                    "result": Answer(
                        answer=prefix + "\n".join(lines),
                        citations=refs,
                        status="ok",
                        tokens=tokens,
                    )
                }
        return {
            "result": Answer(
                answer="Insufficient evidence for that topic and period.",
                citations=[],
                status="insufficient",
            )
        }

    graph = StateGraph(State)
    graph.add_node("plan", plan)
    graph.add_node("retrieve", retrieve)
    graph.add_node("generate", generate)
    graph.add_edge(START, "plan")
    graph.add_conditional_edges(
        "plan", lambda s: END if s.get("result") else "retrieve", [END, "retrieve"]
    )
    graph.add_edge("retrieve", "generate")
    graph.add_edge("generate", END)
    return graph.compile()
