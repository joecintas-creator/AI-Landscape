import math
import config


def categorize(title: str, description: str) -> str:
    text = f"{title} {description}".lower()
    for category, keywords in config.CATEGORY_KEYWORDS:
        if any(kw in text for kw in keywords):
            return category
    return config.DEFAULT_CATEGORY


def quality_score(source: str, metric: int) -> int:
    lo, hi = config.QUALITY_RANGES.get(source, (1, 100000))
    metric = max(metric, 0)
    log_v = math.log10(max(metric, 1))
    log_lo = math.log10(max(lo, 1))
    log_hi = math.log10(max(hi, 1))
    if log_hi == log_lo:
        return 50
    score = (log_v - log_lo) / (log_hi - log_lo) * 100
    return int(max(5, min(100, round(score))))
