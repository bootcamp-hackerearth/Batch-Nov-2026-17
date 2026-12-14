"""Feature calculations for a simple 60-minute reading window."""

from datetime import datetime
from functools import wraps
from math import ceil, fsum
from typing import Callable, Iterable, Mapping, TypeVar

import config
from models.entities import WindowFeature

F = TypeVar("F", bound=Callable)

INDICATORS = ("vibration_rms", "temperature", "current")
WINDOW_SECONDS = 3600


def timed(function: F) -> F:
    """A small decorator that reports how long a function takes."""
    @wraps(function)
    def wrapper(*args, **kwargs):
        from time import perf_counter
        start = perf_counter()
        result = function(*args, **kwargs)
        elapsed = perf_counter() - start
        print(f"[timing] {function.__name__}: {elapsed:.6f} seconds")
        return result
    return wrapper  # type: ignore[return-value]


def _mean(values: list[float]) -> float:
    # math.fsum is exact and about ten times faster than statistics.mean on a
    # 3600-sample window, which matters when a simulator builds thousands of windows.
    return fsum(values) / len(values)


def _kurtosis(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    average = _mean(values)
    deviations = [(value - average) ** 2 for value in values]
    variance = _mean(deviations)
    if variance == 0:
        return 0.0
    fourth_moment = _mean([d * d for d in deviations])
    return fourth_moment / (variance ** 2)


def _slope(xs: list[float], ys: list[float]) -> float:
    """Least-squares slope of ys against xs."""
    if len(xs) < 2:
        return 0.0
    x_mean, y_mean = _mean(xs), _mean(ys)
    denominator = fsum((x - x_mean) ** 2 for x in xs)
    if denominator == 0:
        return 0.0
    return fsum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys)) / denominator


def _temperature_slope(values: list[tuple[datetime, float]]) -> float:
    """Return the least-squares slope in degrees C per hour."""
    if len(values) < 2:
        return 0.0
    start = min(item[0] for item in values)
    return _slope([(item[0] - start).total_seconds() / 3600 for item in values],
                  [item[1] for item in values])


def feature_values(vibration: list[float], temperature_hours: list[float],
                   temperatures: list[float], currents: list[float]) -> dict:
    """The six window features from plain lists of valid samples.

    temperature_hours are the sample times in hours from the first temperature sample.
    The CLI, the API and the simulator all compute features through this one function.
    """
    return {
        "vibration_rms": _mean(vibration) if vibration else 0.0,
        "vibration_peak": max(vibration) if vibration else 0.0,
        "vibration_kurtosis": _kurtosis(vibration),
        "temperature_mean": _mean(temperatures) if temperatures else 0.0,
        "temperature_slope": _slope(temperature_hours, temperatures),
        "current_mean": _mean(currents) if currents else 0.0,
    }


@timed
def calculate_window_features(asset_id: str, readings: list[dict]) -> WindowFeature:
    """Calculate mean, peak, kurtosis, temperature mean/slope and current mean."""
    valid = [item for item in readings if item.get("valid", True)]
    vibration = [float(item["value"]) for item in valid if item["indicator"] == "vibration_rms"]
    temperatures = [
        (datetime.fromisoformat(item["ts"]), float(item["value"]))
        for item in valid if item["indicator"] == "temperature"
    ]
    currents = [float(item["value"]) for item in valid if item["indicator"] == "current"]

    all_times = [datetime.fromisoformat(item["ts"]) for item in valid]
    window_end = max(all_times).isoformat() if all_times else datetime.now().isoformat()

    start = min((t for t, _ in temperatures), default=None)
    hours = [(t - start).total_seconds() / 3600 for t, _ in temperatures] if start else []
    values = feature_values(vibration, hours, [v for _, v in temperatures], currents)
    return WindowFeature(asset_id=asset_id, window_end=window_end, **values)


def arrival_buckets_complete(arrivals: Mapping[str, Iterable[datetime]], start: datetime,
                             end: datetime, interval_seconds: float | None = None) -> bool:
    """Window coverage policy shared by the CLI and the API.

    The sensors sample at a known rate (1 Hz, SAMPLE_INTERVAL_SECONDS in config.py). A
    window is only built when every sampling bucket in (start, end] holds at least one
    arrival for every indicator, that is, no gap is longer than one sampling interval.
    There is no coverage percentage. Arrivals include readings that were later marked
    invalid: an invalid reading proves the sensor reported, but never enters features.
    """
    interval = interval_seconds or config.SAMPLE_INTERVAL_SECONDS
    needed = ceil(WINDOW_SECONDS / interval)
    for indicator in INDICATORS:
        seen = {ceil((stamp - start).total_seconds() / interval)
                for stamp in arrivals.get(indicator, ()) if start < stamp <= end}
        if len(seen) != needed:
            return False
    return True
