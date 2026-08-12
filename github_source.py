"""
Pulls AI-related repos from the GitHub Search API, sorted by stars,
restricted to repos pushed within the lookback window.
Docs: https://docs.github.com/en/rest/search/search#search-repositories
"""
import time
import requests
from datetime import datetime, timedelta, timezone

import config
from categorize import categorize, quality_score

API_URL = "https://api.github.com/search/repositories"


def _headers():
    h = {"Accept": "application/vnd.github+json"}
    if config.GITHUB_TOKEN:
        h["Authorization"] = f"Bearer {config.GITHUB_TOKEN}"
    return h


def fetch():
    since = (datetime.now(timezone.utc) - timedelta(days=config.LOOKBACK_DAYS)).strftime("%Y-%m-%d")
    seen_ids = set()
    items = []

    for keyword in config.GITHUB_KEYWORDS:
        query = f'{keyword} in:name,description pushed:>{since}'
        params = {
            "q": query,
            "sort": "stars",
            "order": "desc",
            "per_page": config.GITHUB_MAX_RESULTS_PER_KEYWORD,
        }
        resp = requests.get(API_URL, headers=_headers(), params=params, timeout=20)
        if resp.status_code == 403:
            print(f"  [github] rate-limited on '{keyword}', skipping remaining keywords")
            break
        resp.raise_for_status()
        data = resp.json()

        for repo in data.get("items", []):
            rid = f"github:{repo['id']}"
            if rid in seen_ids:
                continue
            seen_ids.add(rid)

            title = repo["full_name"]
            desc = repo.get("description") or ""
            stars = repo.get("stargazers_count", 0)
            items.append({
                "id": rid,
                "source": "github",
                "title": title,
                "description": desc,
                "category": categorize(title, desc),
                "published_at": repo.get("pushed_at", repo.get("created_at"))[:10],
                "metric": stars,
                "metric_label": "stars",
                "quality": quality_score("github", stars),
                "url": repo.get("html_url", ""),
                "raw": {"language": repo.get("language"), "topics": repo.get("topics")},
            })

        # GitHub search API: be polite, ~1-2 req/sec even with a token
        time.sleep(1.5)

    print(f"  [github] collected {len(items)} repos")
    return items
