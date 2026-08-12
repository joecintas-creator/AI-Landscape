"""
Pulls popular AI-related videos from YouTube Data API v3.
search.list finds candidates; videos.list fetches accurate view counts
(search.list alone does not return statistics).
Docs: https://developers.google.com/youtube/v3/docs/search/list
      https://developers.google.com/youtube/v3/docs/videos/list
"""
import time
import requests
from datetime import datetime, timedelta, timezone

import config
from categorize import categorize, quality_score

SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
VIDEOS_URL = "https://www.googleapis.com/youtube/v3/videos"


def fetch():
    if not config.YOUTUBE_API_KEY:
        print("  [youtube] no API key configured, skipping")
        return []

    published_after = (datetime.now(timezone.utc) - timedelta(days=config.LOOKBACK_DAYS)) \
        .strftime("%Y-%m-%dT%H:%M:%SZ")

    video_ids = []
    meta_by_id = {}

    for query in config.YOUTUBE_QUERIES:
        params = {
            "key": config.YOUTUBE_API_KEY,
            "q": query,
            "part": "snippet",
            "type": "video",
            "order": "viewCount",
            "publishedAfter": published_after,
            "maxResults": config.YOUTUBE_MAX_RESULTS_PER_QUERY,
        }
        resp = requests.get(SEARCH_URL, params=params, timeout=20)
        if resp.status_code == 403:
            print(f"  [youtube] quota/permission error on '{query}', skipping remaining queries")
            break
        resp.raise_for_status()
        data = resp.json()

        for entry in data.get("items", []):
            vid = entry["id"]["videoId"]
            video_ids.append(vid)
            meta_by_id[vid] = entry["snippet"]

        time.sleep(0.5)

    items = []
    # videos.list accepts up to 50 ids per call
    for i in range(0, len(video_ids), 50):
        batch = video_ids[i:i + 50]
        params = {
            "key": config.YOUTUBE_API_KEY,
            "id": ",".join(batch),
            "part": "statistics",
        }
        resp = requests.get(VIDEOS_URL, params=params, timeout=20)
        resp.raise_for_status()
        data = resp.json()

        for v in data.get("items", []):
            vid = v["id"]
            snippet = meta_by_id.get(vid, {})
            title = snippet.get("title", "")
            desc = (snippet.get("description") or "")[:500]
            views = int(v.get("statistics", {}).get("viewCount", 0))

            items.append({
                "id": f"youtube:{vid}",
                "source": "youtube",
                "title": title,
                "description": desc,
                "category": categorize(title, desc),
                "published_at": (snippet.get("publishedAt") or "")[:10],
                "metric": views,
                "metric_label": "views",
                "quality": quality_score("youtube", views),
                "url": f"https://www.youtube.com/watch?v={vid}",
                "raw": {"channel": snippet.get("channelTitle")},
            })

    print(f"  [youtube] collected {len(items)} videos")
    return items
