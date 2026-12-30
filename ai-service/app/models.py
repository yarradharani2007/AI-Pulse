from datetime import UTC, datetime
from typing import Literal

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    field_validator,
    model_validator,
)

Category = Literal[
    "models",
    "tools",
    "research",
    "agents",
    "generative",
    "developer",
    "business",
    "safety",
    "other",
]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Article(Input):
    title: str = Field(min_length=1, max_length=500)
    description: str = Field(default="", max_length=20000)
    content: str = Field(default="", max_length=50000)
    url: HttpUrl
    source: str = Field(min_length=1, max_length=150)
    published: AwareDatetime
    retrieved: AwareDatetime = Field(default_factory=lambda: datetime.now(UTC))

    @field_validator("published", "retrieved")
    @classmethod
    def valid_date(cls, value):
        if value > datetime.now(UTC):
            raise ValueError("future date")
        return value.astimezone(UTC)

    @field_validator("url")
    @classmethod
    def public_url(cls, value):
        if value.username or value.password:
            raise ValueError("credentials forbidden")
        return value


class Summary(BaseModel):
    headline: str
    summary: str
    takeaways: list[str]
    significance: str
    category: Category
    importance: int = Field(ge=0, le=100)
    relevance: int = Field(ge=0, le=100)
    sources: list[HttpUrl]
    published: AwareDatetime
    sufficient: bool
    tokens: int | None = None


class Story(BaseModel):
    article: Article
    brief: Summary


class Search(Input):
    query: str = Field(min_length=1, max_length=500)
    category: Category | None = None
    since: AwareDatetime | None = None
    until: AwareDatetime | None = None
    limit: int = Field(default=5, ge=1, le=20)

    @model_validator(mode="after")
    def check_window(self):
        if self.since and self.until and self.since >= self.until:
            raise ValueError("since must precede until")
        return self


class Hit(BaseModel):
    story: Story
    passage: str
    score: float


class Chat(Search):
    previous_question: str | None = Field(default=None, max_length=500)
    timezone: str = Field(default="UTC", max_length=64)


class Citation(BaseModel):
    title: str
    urls: list[HttpUrl]
    published: AwareDatetime
    quote: str


class Answer(BaseModel):
    answer: str
    citations: list[Citation] = Field(default_factory=list)
    tokens: int | None = None
    status: Literal["ok", "insufficient", "clarify"]
