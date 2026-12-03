"""F-02 Window features: every 10 minutes per asset, from 1-hour sliding windows.

Pure computation plus an in-memory FeatureStore (no DB, no API, no clock: the caller
supplies window_end).
"""
from __future__ import annotations

import bisect
import math
from datetime import datetime, timedelta, timezone
from typing import Iterable, Iterator, Optional

from entities import Reading, WindowFeature
from ingest.readings import ReadingStore

WINDOW = timedelta(minutes=60)  # window length: valid readings in the last 60 minutes
STEP = timedelta(minutes=10)    # a new window ends every 10 minutes


def _utc(ts: datetime) -> datetime:
    if ts.tzinfo is None:
        return ts.replace(tzinfo=timezone.utc)
    return ts.astimezone(timezone.utc)


def _in_window(readings: Iterable[Reading], window_end: datetime) -> list[Reading]:
    """Valid, finite readings with window_end - 60 min < ts <= window_end, oldest first."""
    start = window_end - WINDOW
    out = [
        r for r in readings
        if r.valid and math.isfinite(r.value) and start < r.ts <= window_end
    ]
    return sorted(out, key=lambda r: r.ts)


def _mean(values: list[float]) -> Optional[float]:
    return sum(values) / len(values) if values else None


def _kurtosis(values: list[float]) -> Optional[float]:
    """Fourth standardised moment m4 / m2^2 (population form, not excess)."""
    n = len(values)
    if n < 2:
        return None
    mean = sum(values) / n
    m2 = sum((v - mean) ** 2 for v in values) / n
    if m2 == 0.0:  # constant signal: undefined
        return None
    m4 = sum((v - mean) ** 4 for v in values) / n
    return m4 / (m2 ** 2)


def _slope_per_hour(points: list[Reading]) -> Optional[float]:
    """Least squares slope of value vs time, in units per hour."""
    n = len(points)
    if n < 2:
        return None
    t0 = points[0].ts
    xs = [(p.ts - t0).total_seconds() / 3600.0 for p in points]
    ys = [p.value for p in points]
    x_mean = sum(xs) / n
    y_mean = sum(ys) / n
    sxx = sum((x - x_mean) ** 2 for x in xs)
    if sxx == 0.0:
        return None
    sxy = sum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys))
    return sxy / sxx


def compute_window_features(
    asset_id: str,
    vibration: Iterable[Reading],
    temperature: Iterable[Reading],
    current: Iterable[Reading],
    window_end: datetime,
) -> WindowFeature:
    """Features for one asset for the 60 minutes ending at window_end.

    A feature with no usable readings (or too few to define it) is None, never 0.
    """
    window_end = _utc(window_end)
    vib = [r.value for r in _in_window(vibration, window_end)]
    temp = _in_window(temperature, window_end)
    cur = [r.value for r in _in_window(current, window_end)]

    return WindowFeature(
        asset_id=asset_id,
        window_end=window_end,
        vibration_rms=_mean(vib),
        vibration_peak=max(vib) if vib else None,
        vibration_kurtosis=_kurtosis(vib),
        temperature_mean=_mean([r.value for r in temp]),
        temperature_slope=_slope_per_hour(temp),
        current_mean=_mean(cur),
    )


def latest_window_end(ts: datetime) -> datetime:
    """Latest 10-minute boundary (:00, :10, :20 ...) at or before ts, in UTC."""
    ts = _utc(ts)
    return ts.replace(minute=ts.minute - ts.minute % 10, second=0, microsecond=0)


def window_ends(first_end: datetime, last_end: datetime) -> Iterator[datetime]:
    """Window end times from first_end to last_end inclusive, every 10 minutes."""
    end = _utc(first_end)
    last = _utc(last_end)
    while end <= last:
        yield end
        end += STEP


class FeatureStore:
    """In-memory window features per asset, kept sorted by window_end."""

    def __init__(self) -> None:
        self._ends: dict[str, list[datetime]] = {}
        self._rows: dict[str, list[WindowFeature]] = {}

    def add(self, feature: WindowFeature) -> None:
        """Store a feature row; a row for the same (asset_id, window_end) is replaced."""
        ends = self._ends.setdefault(feature.asset_id, [])
        rows = self._rows.setdefault(feature.asset_id, [])
        pos = bisect.bisect_left(ends, feature.window_end)
        if pos < len(ends) and ends[pos] == feature.window_end:
            rows[pos] = feature
        else:
            ends.insert(pos, feature.window_end)
            rows.insert(pos, feature)

    def get(self, asset_id: str, start: Optional[datetime] = None,
            end: Optional[datetime] = None) -> list[WindowFeature]:
        """Rows with start < window_end <= end, oldest first."""
        ends = self._ends.get(asset_id, [])
        lo = bisect.bisect_right(ends, _utc(start)) if start is not None else 0
        hi = bisect.bisect_right(ends, _utc(end)) if end is not None else len(ends)
        return self._rows.get(asset_id, [])[lo:hi]

    def latest(self, asset_id: str, count: int = 1) -> list[WindowFeature]:
        """The newest `count` rows (oldest first), e.g. the last 3 windows for F-03."""
        return self._rows.get(asset_id, [])[-count:]


def _readings_or_empty(store: ReadingStore, asset_id: str, indicator: str,
                       start: datetime, end: datetime) -> list[Reading]:
    try:
        return store.get_readings(asset_id, indicator, start, end)
    except KeyError:  # asset has no sensor for this indicator: its features stay None
        return []


def compute_for_asset(readings: ReadingStore, asset_id: str,
                      window_end: datetime) -> WindowFeature:
    """Compute one window for an asset from the ingested readings."""
    window_end = _utc(window_end)
    start = window_end - WINDOW
    return compute_window_features(
        asset_id,
        _readings_or_empty(readings, asset_id, "vibration_rms", start, window_end),
        _readings_or_empty(readings, asset_id, "temperature", start, window_end),
        _readings_or_empty(readings, asset_id, "current", start, window_end),
        window_end,
    )


def compute_and_store(readings: ReadingStore, features: FeatureStore, asset_id: str,
                      first_end: datetime, last_end: datetime) -> list[WindowFeature]:
    """Compute and store every 10-minute window for an asset from first_end to last_end."""
    created = []
    for end in window_ends(first_end, last_end):
        row = compute_for_asset(readings, asset_id, end)
        features.add(row)
        created.append(row)
    return created