#!/usr/bin/env python3
"""
Collects AI-landscape data from GitHub, Reddit, YouTube, and newsletters,
and stores it in a local SQLite database (data.db).

Usage:
    python collect.py                     # run every configured source
    python collect.py --sources github,reddit
    python collect.py --export            # also regenerate dashboard.html after collecting
    python collect.py --export-only        # skip collection, just rebuild the dashboard from existing data
"""
import argparse
import sys
import traceback

import config
import db
from sources import github_source, reddit_source, youtube_source, newsletter_source

FETCHERS = {
    "github": github_source.fetch,
    "reddit": reddit_source.fetch,
    "youtube": youtube_source.fetch,
    "newsletter": newsletter_source.fetch,
}


def run(sources):
    conn = db.get_conn()
    total = 0
    for name in sources:
        fetch_fn = FETCHERS[name]
        print(f"[{name}] fetching…")
        try:
            items = fetch_fn()
        except Exception as e:
            print(f"  [{name}] FAILED: {e}", file=sys.stderr)
            traceback.print_exc()
            continue
        if items:
            n = db.upsert_items(conn, items)
            total += n
    conn.close()
    print(f"\nDone. {total} items upserted into {config.DB_PATH}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--sources", default="github,reddit,youtube,newsletter",
        help="comma-separated subset of: github,reddit,youtube,newsletter",
    )
    parser.add_argument("--export", action="store_true", help="rebuild dashboard.html after collecting")
    parser.add_argument("--export-only", action="store_true", help="skip collection, just rebuild dashboard.html")
    args = parser.parse_args()

    if not args.export_only:
        requested = [s.strip() for s in args.sources.split(",") if s.strip()]
        unknown = set(requested) - set(FETCHERS)
        if unknown:
            parser.error(f"unknown source(s): {', '.join(unknown)}. choose from {list(FETCHERS)}")
        run(requested)

    if args.export or args.export_only:
        import export_dashboard
        export_dashboard.main()


if __name__ == "__main__":
    main()
