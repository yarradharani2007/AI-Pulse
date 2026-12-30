import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from bs4 import BeautifulSoup
from pydantic import HttpUrl

from app.models import Article


def clean(text):
    if "<" in text or "&" in text:
        text = BeautifulSoup(text, "html.parser").get_text(" ", strip=True)
    text = re.sub(r"(?i)(?:https?://|www\.)\S+", "[link omitted]", text)
    return " ".join(text.split())


def normalize(item):
    u = urlsplit(str(item.url))
    params = [
        (k, v)
        for k, v in parse_qsl(u.query, keep_blank_values=True)
        if not k.lower().startswith("utm_") and k.lower() not in {"fbclid", "gclid"}
    ]
    url = HttpUrl(urlunsplit((u.scheme, u.netloc, u.path, urlencode(params), "")))
    title = clean(item.title)
    if not title:
        return None
    return item.model_copy(
        update={
            "title": title,
            "content": clean(item.content),
            "description": clean(item.description),
            "url": url,
        }
    )


def terms(text):
    return set(re.findall(r"[\w]+", text.casefold()))


def similarity(a, b):
    left, right = terms(a), terms(b)
    return len(left & right) / max(1, len(left | right))


def related(a, b):
    if a.url == b.url:
        return True
    if abs((a.published - b.published).total_seconds()) > 5 * 86400:
        return False
    if re.findall(r"\d+", a.title) != re.findall(r"\d+", b.title):
        return False
    aa, bb = a.content or a.description, b.content or b.description
    return (
        a.title.casefold() == b.title.casefold()
        or (min(len(aa), len(bb)) > 100 and similarity(aa, bb) >= 0.9)
        or (similarity(a.title, b.title) >= 0.75 and similarity(aa, bb) >= 0.65)
    )


def relevant(a: Article):
    words = terms(a.title + " " + a.description + " " + a.content[:2000])
    return bool(
        words
        & {
            "ai",
            "llm",
            "llms",
            "gpt",
            "openai",
            "agentic",
            "agents",
            "anthropic",
            "transformer",
            "transformers",
            "gemini",
            "neural",
            "deepmind",
            "embeddings",
            "diffusion",
            "chatgpt",
            "mistral",
            "claude",
            "pytorch",
            "huggingface",
        }
        or re.search(
            r"machine learning|deep learning|artificial intelligence|language model",
            a.title + " " + a.description,
            re.IGNORECASE,
        )
        or a.source in {"arXiv", "Hugging Face", "OpenAI", "Google AI"}
    )


def group(items):
    groups = []
    for raw in sorted(items, key=lambda a: a.published, reverse=True):
        item = normalize(raw)
        if not item or not relevant(item):
            continue
        for batch in groups:
            if related(item, batch[0]):
                if all(item.url != other.url for other in batch):
                    batch.append(item)
                break
        else:
            groups.append([item])
    return groups
