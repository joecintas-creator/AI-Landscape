"""
All the knobs live here. Edit this file to change what gets tracked —
no need to touch the fetcher code for routine tuning.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "data.db"
DASHBOARD_TEMPLATE = BASE_DIR / "dashboard_template.html"
DASHBOARD_OUTPUT = BASE_DIR / "dashboard.html"

# How far back to pull "new" items on each run.
LOOKBACK_DAYS = int(os.getenv("LOOKBACK_DAYS", 14))

# How many days of history to include when exporting the dashboard
# (the DB keeps everything forever; this just controls what's displayed).
EXPORT_WINDOW_DAYS = int(os.getenv("EXPORT_WINDOW_DAYS", 30))

# ---------------- credentials (read from .env) ----------------
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN") or None
REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID") or None
REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET") or None
REDDIT_USER_AGENT = os.getenv("REDDIT_USER_AGENT", "ai-landscape-tracker/1.0")
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY") or None

# ---------------- GitHub ----------------
# Repos matching any of these keywords (searched in name+description),
# pushed within LOOKBACK_DAYS, sorted by stars.
GITHUB_KEYWORDS = [
    "llm", "ai agent", "claude code", "mcp server", "rag", "ai coding",
    "vector database", "inference engine", "vibe coding", "ai assistant",
]
GITHUB_MAX_RESULTS_PER_KEYWORD = 15

# ---------------- Reddit ----------------
SUBREDDITS = [
    "LocalLLaMA", "singularity", "artificial", "OpenAI",
    "ClaudeAI", "MachineLearning", "ChatGPT",
]
REDDIT_TOP_LIMIT = 15
REDDIT_TIME_FILTER = "week"  # hour, day, week, month, year, all

# ---------------- YouTube ----------------
YOUTUBE_QUERIES = [
    "Claude Code tutorial", "Cursor AI tutorial", "AI agent framework",
    "LLM fine-tuning tutorial", "AI coding tools 2026",
]
YOUTUBE_MAX_RESULTS_PER_QUERY = 10

# ---------------- Newsletters (RSS/Atom) ----------------
# Add / remove feeds freely. Most newsletter platforms (Substack, Buttondown,
# beehiiv, ghost) expose an RSS feed even if it's not advertised —
# usually at /feed, /rss, or /feed.xml.
NEWSLETTER_FEEDS = [
    "https://buttondown.com/ai_news/rss",
    "https://www.latent.space/feed",
    "https://simonwillison.net/atom/everything/",
    # Add your own, e.g.:
    # "https://yournewsletter.substack.com/feed",
]

# ---------------- Categorization ----------------
# First matching category wins; order matters. Falls back to "Uncategorized".
CATEGORY_KEYWORDS = [
    ("Coding Agents & IDEs", [
        "claude code", "cursor", "copilot", "codex", "ide", "code review",
        "vibe cod", "coding agent", "devin", "windsurf", "cline",
    ]),
    ("AI Agent Frameworks", [
        "agent framework", "multi-agent", "autonomous agent", "agent orchestration",
        "crewai", "autogen", "agent sdk",
    ]),
    ("Open Source & Local AI", [
        "local llm", "open weight", "open-weight", "llama.cpp", "ollama",
        "self-host", "quantiz", "gguf",
    ]),
    ("LLM Models & Research", [
        "benchmark", "fine-tun", "training data", "model release", "paper",
        "arxiv", "reasoning model", "research",
    ]),
    ("Video & Creative AI", [
        "video generation", "image generation", "diffusion", "text-to-video",
        "creative ai", "voice clone", "music generation",
    ]),
    ("Policy & Ethics", [
        "regulation", "lawsuit", "copyright", "policy", "safety", "alignment",
        "ban", "lobby", "ethic",
    ]),
    ("Industry & Funding", [
        "raises", "valuation", "funding", "acquisition", "ipo", "series a",
        "series b", "series c", "revenue",
    ]),
    ("Tools & Infrastructure", [
        "infrastructure", "api gateway", "vector database", "inference engine",
        "sandbox", "deployment", "mcp server", "pipeline",
    ]),
]
DEFAULT_CATEGORY = "Uncategorized"

# ---------------- Quality score normalization ----------------
# (low, high) engagement anchors per source, log-scaled to 0-100.
# Tune these as your own dataset grows — they're deliberately rough.
QUALITY_RANGES = {
    "github": (5, 50000),
    "reddit": (5, 10000),
    "youtube": (500, 2000000),
    "newsletter": (100, 1500000),
}
