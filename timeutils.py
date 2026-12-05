"""Shared time helper: accept a datetime or an ISO-8601 string."""
from datetime import datetime


def to_datetime(ts):
    if isinstance(ts, datetime):
        return ts
    try:
        return datetime.fromisoformat(ts)
    except (TypeError, ValueError) as error:
        raise ValueError(f"Bad timestamp: {ts!r}") from error
