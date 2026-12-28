import re
from datetime import datetime, timedelta, timezone

MAX_AGE_MINUTES = 90  


def report_age_minutes(raw, now=None):
    """Age of a report from its DDHHMMZ group, or None if it cannot be read."""
    now = now or datetime.now(timezone.utc)
    match = re.search(r"\b(\d{2})(\d{2})(\d{2})Z\b", raw)
    if not match:
        return None
    day, hour, minute = map(int, match.groups())
    previous_month = now.replace(day=1) - timedelta(days=1)
    for month in (now, previous_month):
        try:
            seen = month.replace(day=day, hour=hour, minute=minute, second=0, microsecond=0)
        except ValueError:
            continue
        if seen <= now + timedelta(minutes=10):  # allow small clock differences
            return max(0, int((now - seen).total_seconds() // 60))
    return None


def check_freshness(result, raw, now=None):
    """Replace the risk with Unavailable if the report is old or undated."""
    age = report_age_minutes(raw, now)
    if age is None:
        return {"risk": "Unavailable", "reasons": ["Report time unknown"]}
    if age > MAX_AGE_MINUTES:
        return {"risk": "Unavailable", "reasons": [f"Report is {age} minutes old"]}
    return result