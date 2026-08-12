import sqlite3
import json
from datetime import datetime, timezone
import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS items (
    id            TEXT PRIMARY KEY,
    source        TEXT NOT NULL,
    title         TEXT NOT NULL,
    description   TEXT,
    category      TEXT,
    published_at  TEXT,        -- ISO date the item itself was published/created
    metric        INTEGER,      -- stars / upvotes / views / est. readers
    metric_label  TEXT,
    quality       INTEGER,
    url           TEXT,
    raw_json      TEXT,         -- original API payload, for debugging / re-processing
    collected_at  TEXT NOT NULL -- when our script last saw this item
);
CREATE INDEX IF NOT EXISTS idx_items_source ON items(source);
CREATE INDEX IF NOT EXISTS idx_items_published ON items(published_at);
"""


def get_conn():
    conn = sqlite3.connect(config.DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.executescript(SCHEMA)
    return conn


def upsert_items(conn, items: list[dict]):
    """
    items: list of dicts with keys
      id, source, title, description, category, published_at,
      metric, metric_label, quality, url, raw (any JSON-serializable object)
    Re-running with the same id updates metric/quality (engagement changes
    over time) but keeps the row instead of duplicating it.
    """
    now = datetime.now(timezone.utc).isoformat()
    rows = [
        (
            it["id"], it["source"], it["title"], it.get("description", ""),
            it.get("category", config.DEFAULT_CATEGORY), it.get("published_at"),
            it.get("metric", 0), it.get("metric_label", ""), it.get("quality", 0),
            it.get("url", ""), json.dumps(it.get("raw", {})), now,
        )
        for it in items
    ]
    conn.executemany(
        """
        INSERT INTO items (id, source, title, description, category, published_at,
                            metric, metric_label, quality, url, raw_json, collected_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            title=excluded.title,
            description=excluded.description,
            category=excluded.category,
            metric=excluded.metric,
            metric_label=excluded.metric_label,
            quality=excluded.quality,
            collected_at=excluded.collected_at
        """,
        rows,
    )
    conn.commit()
    return len(rows)


def fetch_items(conn, since_days: int | None = None):
    q = "SELECT id, source, title, description, category, published_at, metric, metric_label, quality, url FROM items"
    params = []
    if since_days is not None:
        q += " WHERE date(published_at) >= date('now', ?)"
        params.append(f"-{since_days} days")
    q += " ORDER BY published_at DESC"
    cur = conn.execute(q, params)
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, row)) for row in cur.fetchall()]
