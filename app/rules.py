"""Threshold and trend rules (database-independent logic)."""
from datetime import timedelta

from .config import Settings

STEP = timedelta(minutes=10)


def threshold_events(rows, limit, consecutive=Settings.consecutive_readings):
    """One event per breach: at the Nth reading in a row with no time gap."""
    run, previous = [], None
    for time, value in rows:
        if previous and time - previous != STEP:
            run = []
        run = run + [time] if value > limit else []
        previous = time
        if len(run) == consecutive:
            yield "threshold", run[0], time


def trend_events(rows, trend_factor=Settings.trend_factor):
    """One event each time the 1-hour mean rises above trend_factor x the prior 144 mean."""
    active = False
    for i in range(149, len(rows)):
        day = sum(v for _, v in rows[i - 149:i - 5]) / 144
        hour = sum(v for _, v in rows[i - 5:i + 1]) / 6
        breach = day > 0 and hour > trend_factor * day
        if breach and not active:
            yield "trend", rows[i - 5][0], rows[i][0]
        active = breach
