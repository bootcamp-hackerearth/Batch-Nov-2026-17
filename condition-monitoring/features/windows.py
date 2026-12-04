"""Feature calculations for a simple 60-minute reading window."""

from datetime import datetime
from functools import wraps
from statistics import mean
from typing import Callable, TypeVar
from models.entities import WindowFeature

F = TypeVar("F", bound=Callable)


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


def _kurtosis(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    average = mean(values)
    variance = mean([(value - average) ** 2 for value in values])
    if variance == 0:
        return 0.0
    fourth_moment = mean([(value - average) ** 4 for value in values])
    return fourth_moment / (variance ** 2)


def _temperature_slope(values: list[tuple[datetime, float]]) -> float:
    """Return the least-squares slope in degrees C per hour."""
    if len(values) < 2:
        return 0.0
    start = min(item[0] for item in values)
    xs = [(item[0] - start).total_seconds() / 3600 for item in values]
    ys = [item[1] for item in values]
    x_mean, y_mean = mean(xs), mean(ys)
    denominator = sum((x - x_mean) ** 2 for x in xs)
    if denominator == 0:
        return 0.0
    return sum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys)) / denominator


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

    return WindowFeature(
        asset_id=asset_id,
        window_end=window_end,
        vibration_rms=mean(vibration) if vibration else 0.0,
        vibration_peak=max(vibration) if vibration else 0.0,
        vibration_kurtosis=_kurtosis(vibration),
        temperature_mean=mean([value for _, value in temperatures]) if temperatures else 0.0,
        temperature_slope=_temperature_slope(temperatures),
        current_mean=mean(currents) if currents else 0.0,
    )
