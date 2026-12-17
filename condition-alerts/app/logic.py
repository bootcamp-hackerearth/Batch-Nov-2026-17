from collections import deque
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation

RANGES = {"vibration_rms": (0, 100), "temperature": (-20, 150), "current": (0, 500)}
STEP = timedelta(minutes=10)

def valid(indicator, value):
    if value is None:
        return False
    lo, hi = RANGES[indicator]
    try:
        number = Decimal(str(value))
        return number.is_finite() and lo <= number <= hi
    except (InvalidOperation, ValueError):
        return False

@dataclass(frozen=True)
class Event:
    raised_at: datetime
    kind: str
    first_reading_time: datetime

@dataclass
class Episode:
    start: datetime
    end: datetime
    event: Event

def rule_episodes(rows, limit, consecutive=3, factor=Decimal("1.3")):
    
    if limit is not None:
        limit = Decimal(str(limit))
    factor = Decimal(str(factor))
    spans = []
    streak = 0
    previous = first = None
    threshold_span = trend_span = None
    window = deque()
    hour = day = Decimal(0)
    for stamp, raw in rows:
        value = Decimal(str(raw))
        if limit is not None and value > limit:
            if previous is None or stamp - previous != STEP:
                streak = 0
                threshold_span = None
            if streak == 0:
                first = stamp
            streak += 1
            if streak == consecutive:
                threshold_span = Episode(first, stamp, Event(stamp, "threshold", first))
                spans.append(threshold_span)
            elif streak > consecutive:
                threshold_span.end = stamp
        else:
            streak = 0
            threshold_span = None
        previous = stamp

        if len(window) >= 6:
            moved = window[-6][1]
            hour -= moved
            day += moved
        window.append((stamp, value))
        hour += value
        if len(window) > 150:
            day -= window.popleft()[1]
        active = len(window) == 150 and day > 0 and hour * 144 > factor * day * 6
        if active:
            if trend_span is None:
                trend_span = Episode(stamp, stamp, Event(stamp, "trend", window[-6][0]))
                spans.append(trend_span)
            else:
                trend_span.end = stamp
        else:
            trend_span = None

    merged = []
    def rank(event):
        return (event.kind != "threshold", event.raised_at)
    for span in sorted(spans, key=lambda s: (s.start, s.end)):
        if merged and span.start <= merged[-1].end:
            current = merged[-1]
            current.end = max(current.end, span.end)
            if rank(span.event) < rank(current.event):
                current.event = span.event
        else:
            merged.append(Episode(span.start, span.end, span.event))
    return merged

def choose_event(history, start, end, limit, reviewed_times=(), consecutive=3,
                 factor=Decimal("1.3")):
    selected = [row for row in history if start <= row[0] <= end]
    canonical = rule_episodes(history, limit, consecutive, factor)
    candidates = rule_episodes(selected, limit, consecutive, factor)
    old = set(reviewed_times)
    index = 0
    for episode in candidates:
        event = episode.event
        while index < len(canonical) and canonical[index].end < event.raised_at:
            index += 1
        if index < len(canonical):
            full = canonical[index]
            if full.start <= event.raised_at <= full.end:
                if any(full.start <= stamp <= full.end for stamp in old):
                    continue
        return event
    return None

def sensor_status(last, as_of, silent_minutes=30):
    return "silent" if last is None or as_of-last > timedelta(minutes=silent_minutes) else "ok"

def order_terms(criticality, now):
    priority, hours = {"A": ("P1", 24), "B": ("P2", 72), "C": ("P3", 168)}[criticality]
    return priority, now + timedelta(hours=hours)