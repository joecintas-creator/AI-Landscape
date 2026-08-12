# AI Landscape Tracker

Collects AI-tooling data from GitHub, Reddit, YouTube, and newsletters into a local
SQLite database, then renders it into the same filterable/searchable dashboard you
saw as a one-off snapshot — except this version refreshes itself.

## 1. Setup

```bash
cd ai-landscape
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Then open `.env` and fill in whichever keys you have. **You don't need all four —
any source without credentials is skipped automatically.**

### Getting each key

- **GitHub** (optional, raises rate limit): [github.com/settings/tokens](https://github.com/settings/tokens) → generate a classic token, no scopes needed for public repo search.
- **Reddit**: [reddit.com/prefs/apps](https://www.reddit.com/prefs/apps) → "create app" → choose **script** → gives you a client ID (under the app name) and secret.
- **YouTube**: [console.cloud.google.com](https://console.cloud.google.com/) → new project → enable "YouTube Data API v3" → Credentials → create API key. Free tier is 10,000 quota units/day; each search costs 100 units, so keep `YOUTUBE_QUERIES` short or you'll burn quota fast.
- **Newsletters**: no key needed. Add RSS feed URLs to `NEWSLETTER_FEEDS` in `config.py`. Most Substack/Buttondown/beehiiv/Ghost newsletters expose one at `/feed`, `/rss`, or `/feed.xml` even if it's not linked anywhere.

## 2. Run it

```bash
# collect from every configured source, then build the dashboard
python collect.py --export

# collect from specific sources only
python collect.py --sources github,reddit --export

# just rebuild dashboard.html from whatever's already in data.db
python collect.py --export-only
```

Open `dashboard.html` in a browser afterward — it's a static file, no server needed.

## 3. What it does

```
collect.py          → orchestrates the 4 fetchers below, upserts into data.db
sources/
  github_source.py    GitHub Search API, repos matching AI keywords, sorted by stars
  reddit_source.py    Reddit OAuth API, top posts/week from configured subreddits
  youtube_source.py   YouTube Data API v3, top videos for configured search queries
  newsletter_source.py RSS/Atom feeds, no key required
categorize.py        keyword-based category tagging + quality score (0–100, log-scaled
                      per source: stars / upvotes / views, normalized against config.QUALITY_RANGES)
db.py                SQLite storage — items are upserted by id, so re-running updates
                      engagement numbers on existing items instead of duplicating them
export_dashboard.py  reads data.db, injects JSON into dashboard_template.html → dashboard.html
```

`data.db` keeps every item you've ever collected. `EXPORT_WINDOW_DAYS` in `config.py`
controls how much of that history shows up in the dashboard (default 30 days) —
the database itself is untouched, so you can widen the window later without
re-collecting anything.

## 4. Tuning

Everything you're likely to want to change lives in `config.py`:
subreddit list, GitHub/YouTube search keywords, newsletter feeds, category
keyword rules, lookback window, and the quality-score normalization ranges.
No need to touch the fetcher code for routine adjustments.

## 5. Running on a schedule

**macOS / Linux — cron:**

```bash
crontab -e
# add a line to run every morning at 7am:
0 7 * * * cd /path/to/ai-landscape && /path/to/venv/bin/python collect.py --export >> collect.log 2>&1
```

**macOS / Linux — systemd timer (more robust than cron):**

`~/.config/systemd/user/ai-landscape.service`
```ini
[Unit]
Description=AI Landscape Tracker

[Service]
Type=oneshot
WorkingDirectory=/path/to/ai-landscape
ExecStart=/path/to/venv/bin/python collect.py --export
```

`~/.config/systemd/user/ai-landscape.timer`
```ini
[Unit]
Description=Run AI Landscape Tracker daily

[Timer]
OnCalendar=07:00
Persistent=true

[Install]
WantedBy=timers.target
```

```bash
systemctl --user enable --now ai-landscape.timer
```

**Windows — Task Scheduler:**
Create a task → Trigger: Daily → Action: Start a program →
Program: `C:\path\to\venv\Scripts\python.exe` →
Arguments: `collect.py --export` →
Start in: `C:\path\to\ai-landscape`

## 6. Notes and limits

- **Rate limits**: GitHub search (10–30 req/min), Reddit (~60 req/min via OAuth), YouTube (10,000 quota units/day). The fetchers back off politely but a very aggressive schedule (e.g. hourly) can still burn through YouTube's daily quota — daily or twice-daily runs are a safer default.
- **Newsletter engagement**: RSS doesn't expose subscriber or read counts, so newsletter items get a flat placeholder quality score, visibly marked with `~` in the dashboard. If you want real numbers, you'd need each platform's own analytics API (varies per newsletter tool) — out of scope here but the `newsletter_source.py` structure would support bolting one on per-feed.
- **Categorization** is keyword-based, not a model call — fast and free, but it will occasionally miscategorize. Adjust `CATEGORY_KEYWORDS` in `config.py` as you notice patterns.
- **Quality score** is a relative-attention heuristic (log-scaled engagement), not a truth signal — a viral post about a bad tool will still score high. Treat it as "what got noticed," not "what's good."
