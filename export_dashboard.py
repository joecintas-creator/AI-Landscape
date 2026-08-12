#!/usr/bin/env python3
"""
Rebuilds dashboard.html from the current contents of data.db.
Run directly (`python export_dashboard.py`) or via `python collect.py --export`.
"""
import json
from datetime import datetime, timezone

import config
import db


def _row_to_item(row: dict) -> dict:
    return {
        "id": row["id"],
        "source": row["source"],
        "title": row["title"],
        "desc": row["description"] or "",
        "category": row["category"] or config.DEFAULT_CATEGORY,
        "date": row["published_at"] or "",
        "metric": row["metric"] or 0,
        "metricLabel": row["metric_label"] or "",
        "quality": row["quality"] or 0,
        "url": row["url"] or "",
        "approx": row["source"] == "newsletter",  # RSS metric is a placeholder, flag it
    }


def main():
    conn = db.get_conn()
    rows = db.fetch_items(conn, since_days=config.EXPORT_WINDOW_DAYS)
    conn.close()

    items = [_row_to_item(r) for r in rows]

    template = config.DASHBOARD_TEMPLATE.read_text(encoding="utf-8")
    html = template.replace("/*__ITEMS_JSON__*/", json.dumps(items))
    html = html.replace("__COMPILED_DATE__", datetime.now(timezone.utc).strftime("%d %b %Y %H:%M UTC"))
    html = html.replace("__EXPORT_WINDOW_DAYS__", str(config.EXPORT_WINDOW_DAYS))

    config.DASHBOARD_OUTPUT.write_text(html, encoding="utf-8")
    print(f"Wrote {config.DASHBOARD_OUTPUT} with {len(items)} items "
          f"(last {config.EXPORT_WINDOW_DAYS} days).")


if __name__ == "__main__":
    main()
