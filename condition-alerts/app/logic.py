"""Pure condition detection and maintenance rules."""

from collections import deque
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation

RANGES = {"vibration_rms": (0, 100), "temperature": (-20, 150), "current": (0, 500)}

STEP = timedelta(minutes=10)
ReadingValue = Decimal | int | float | str
Reading = tuple[datetime, ReadingValue]
DecimalReading = tuple[datetime, Decimal]


def valid(indicator: str, value: ReadingValue | None) -> bool:
    """Check the physical range before using a reading."""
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


def _threshold_episodes(
    rows: Sequence[DecimalReading], limit: Decimal | None, consecutive: int
) -> list[Episode]:
    """Group consecutive above-limit readings without crossing time gaps."""
    if limit is None:
        return []
    spans: list[Episode] = []
    streak = 0
    previous = first = None
    threshold_span = None
    for stamp, value in rows:
        if value <= limit:
            streak = 0
            threshold_span = None
        else:
            if previous is None or stamp - previous != STEP:
                streak = 0
                threshold_span = None
            if streak == 0:
                first = stamp
            streak += 1
            if streak == consecutive:
                threshold_span = Episode(first, stamp, Event(stamp, "threshold", first))
                spans.append(threshold_span)
            elif threshold_span is not None:
                threshold_span.end = stamp
        previous = stamp
    return spans


def _trend_episodes(rows: Sequence[DecimalReading], factor: Decimal) -> list[Episode]:
    """Compare rolling means using running sums of 6 and 144 valid readings."""
    spans: list[Episode] = []
    trend_span = None
    window: deque[DecimalReading] = deque()
    hour = day = Decimal(0)
    for stamp, value in rows:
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
    return spans


def _event_rank(event: Event) -> tuple[bool, datetime]:
    return event.kind != "threshold", event.raised_at


def _merge_episodes(spans: Sequence[Episode]) -> list[Episode]:
    """Prefer a threshold alert only when rule episodes overlap."""
    merged: list[Episode] = []
    for span in sorted(spans, key=lambda s: (s.start, s.end)):
        if merged and span.start <= merged[-1].end:
            current = merged[-1]
            current.end = max(current.end, span.end)
            if _event_rank(span.event) < _event_rank(current.event):
                current.event = span.event
        else:
            merged.append(Episode(span.start, span.end, span.event))
    return merged


def rule_episodes(
    rows: Iterable[Reading],
    limit: ReadingValue | None,
    consecutive: int = 3,
    factor: ReadingValue = Decimal("1.3"),
) -> list[Episode]:
    """Find threshold and trend episodes in chronological valid readings."""
    limit = Decimal(str(limit)) if limit is not None else None
    factor = Decimal(str(factor))
    normalized = [(stamp, Decimal(str(raw))) for stamp, raw in rows]
    threshold = _threshold_episodes(normalized, limit, consecutive)
    trend = _trend_episodes(normalized, factor)
    return _merge_episodes(threshold + trend)


def choose_event(
    history: Sequence[Reading],
    start: datetime,
    end: datetime,
    limit: ReadingValue | None,
    reviewed_times: Iterable[datetime] = (),
    consecutive: int = 3,
    factor: ReadingValue = Decimal("1.3"),
) -> Event | None:
    """Find the first eligible event not already recorded for its episode."""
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


def sensor_status(
    last: datetime | None, as_of: datetime, silent_minutes: int = 30
) -> str:
    """A missing reading or a delay strictly above the limit means silence."""
    return (
        "silent"
        if last is None or as_of - last > timedelta(minutes=silent_minutes)
        else "ok"
    )


def order_terms(criticality: str, now: datetime) -> tuple[str, datetime]:
    """Map asset criticality to work-order priority and due date."""
    priority, hours = {"A": ("P1", 24), "B": ("P2", 72), "C": ("P3", 168)}[criticality]
    return priority, now + timedelta(hours=hours)
