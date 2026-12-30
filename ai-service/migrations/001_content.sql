CREATE EXTENSION IF NOT EXISTS vector;
CREATE SCHEMA IF NOT EXISTS content;
CREATE TABLE IF NOT EXISTS content.stories (
    url text PRIMARY KEY,
    published timestamptz NOT NULL,
    category text NOT NULL,
    model text NOT NULL,
    payload jsonb NOT NULL
);
CREATE INDEX IF NOT EXISTS stories_date ON content.stories (published DESC);
CREATE TABLE IF NOT EXISTS content.chunks (
    url text REFERENCES content.stories(url) ON DELETE CASCADE,
    position integer NOT NULL,
    passage text NOT NULL,
    embedding vector(384) NOT NULL,
    PRIMARY KEY (url, position)
);
