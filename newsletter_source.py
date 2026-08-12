"""
Pulls recent entries from RSS/Atom feeds listed in config.NEWSLETTER_FEEDS.
No API key required. Since RSS doesn't expose subscriber/read counts,
'metric' here is a stand-in engagement proxy (0 if the feed gives nothing
better) — treat newsletter quality scores as rough by design.
"""
import hashlib
import feedparser
from datetime import datetime, timedelta, timezone
from time import mktime

import config
from categorize import categorize, quality_score


def _entry_id(feed_url: str, entry) -> str:
    raw = entry.get("id") or entry.get("link") or entry.get("title", "")
    h = hashlib.sha1(f"{feed_url}:{raw}".encode()).hexdigest()[:16]
    return f"newsletter:{h}"


def fetch():
    if not config.NEWSLETTER_FEEDS:
        print("  [newsletter] no feeds configured, skipping")
        return []

    cutoff = datetime.now(timezone.utc) - timedelta(days=config.LOOKBACK_DAYS)
    items = []

    for feed_url in config.NEWSLETTER_FEEDS:
        parsed = feedparser.parse(feed_url)
        if parsed.bozo and not parsed.entries:
            print(f"  [newsletter] could not parse {feed_url}, skipping")
            continue

        source_name = parsed.feed.get("title", feed_url)

        for entry in parsed.entries:
            published_struct = entry.get("published_parsed") or entry.get("updated_parsed")
            if published_struct:
                published_dt = datetime.fromtimestamp(mktime(published_struct), tz=timezone.utc)
            else:
                published_dt = datetime.now(timezone.utc)

            if published_dt < cutoff:
                continue

            title = entry.get("title", "")
            summary = (entry.get("summary") or "")[:500]

            items.append({
                "id": _entry_id(feed_url, entry),
                "source": "newsletter",
                "title": f"{source_name} — {title}" if source_name else title,
                "description": summary,
                "category": categorize(title, summary),
                "published_at": published_dt.strftime("%Y-%m-%d"),
                # RSS gives no engagement number; default to a flat low value
                # so these don't get an artificially inflated quality score.
                "metric": 100,
                "metric_label": "readers (unknown)",
                "quality": quality_score("newsletter", 100),
                "url": entry.get("link", ""),
                "raw": {"feed": feed_url},
            })

    print(f"  [newsletter] collected {len(items)} entries")
    return items
