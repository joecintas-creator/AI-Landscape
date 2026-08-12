"""
Pulls top posts from configured subreddits using Reddit's OAuth API
(read-only "script" app credentials — see .env.example for setup).
Docs: https://www.reddit.com/dev/api#GET_top
"""
import time
import requests
from datetime import datetime, timezone

import config
from categorize import categorize, quality_score

TOKEN_URL = "https://www.reddit.com/api/v1/access_token"
API_BASE = "https://oauth.reddit.com"


def _get_token():
    if not (config.REDDIT_CLIENT_ID and config.REDDIT_CLIENT_SECRET):
        return None
    resp = requests.post(
        TOKEN_URL,
        auth=(config.REDDIT_CLIENT_ID, config.REDDIT_CLIENT_SECRET),
        data={"grant_type": "client_credentials"},
        headers={"User-Agent": config.REDDIT_USER_AGENT},
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def fetch():
    token = _get_token()
    if not token:
        print("  [reddit] no credentials configured, skipping")
        return []

    headers = {
        "Authorization": f"Bearer {token}",
        "User-Agent": config.REDDIT_USER_AGENT,
    }
    items = []

    for sub in config.SUBREDDITS:
        params = {"limit": config.REDDIT_TOP_LIMIT, "t": config.REDDIT_TIME_FILTER}
        resp = requests.get(f"{API_BASE}/r/{sub}/top", headers=headers, params=params, timeout=20)
        if resp.status_code == 429:
            print(f"  [reddit] rate-limited on r/{sub}, skipping remaining subreddits")
            break
        resp.raise_for_status()
        data = resp.json()

        for child in data.get("data", {}).get("children", []):
            post = child["data"]
            rid = f"reddit:{post['id']}"
            title = post.get("title", "")
            body = (post.get("selftext") or "")[:500]
            upvotes = post.get("ups", 0)
            created = datetime.fromtimestamp(post.get("created_utc", 0), tz=timezone.utc)

            items.append({
                "id": rid,
                "source": "reddit",
                "title": title,
                "description": body,
                "category": categorize(title, body),
                "published_at": created.strftime("%Y-%m-%d"),
                "metric": upvotes,
                "metric_label": "upvotes",
                "quality": quality_score("reddit", upvotes),
                "url": f"https://reddit.com{post.get('permalink', '')}",
                "raw": {"subreddit": sub, "num_comments": post.get("num_comments")},
            })

        time.sleep(1.0)

    print(f"  [reddit] collected {len(items)} posts")
    return items
