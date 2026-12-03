"""F-02 Window features (TDD section 15). Pure functions: no DB, no clock, no I/O."""
from __future__ import annotations

import math
from datetime import datetime, timedelta
from typing import Iterable, Optional

from entities import Reading, WindowFeatures

WINDOW = timedelta(minutes=60)  # "valid readings in the last 60 minutes"


def _in_window(readings: Iterable[Reading], window_end: datetime) -> list[Reading]:
    """Valid readings with window_end - 60 min < ts <= window_end."""
    start = window_end - WINDOW
    return [
        r for r in readings
        if r.valid and math.isfinite(r.value) and start < r.ts <= window_end
    ]


def _kurtosis(values: list[float]) -> Optional[float]:
    """Fourth standardised moment: m4 / m2^2 (population form, not excess)."""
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
    if sxx == 0.0:  # all timestamps identical
        return None
    sxy = sum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys))
    return sxy / sxx


def compute_window_features(
    vibration: Iterable[Reading],
    temperature: Iterable[Reading],
    window_end: datetime,
) -> WindowFeatures:
    """Features for one asset for the 60 minutes ending at window_end."""
    vib_values = [r.value for r in _in_window(vibration, window_end)]
    temp = sorted(_in_window(temperature, window_end), key=lambda r: r.ts)

    if vib_values:
        rms = sum(vib_values) / len(vib_values)  # TDD: "mean of vibration values"
        peak = max(vib_values)
        kurt = _kurtosis(vib_values)
    else:
        rms = peak = kurt = None

    return WindowFeatures(
        vibration_rms=rms,
        vibration_peak=peak,
        vibration_kurtosis=kurt,
        temperature_slope=_slope_per_hour(temp),
    )