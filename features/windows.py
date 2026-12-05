"""F-02: Feature windows (the pure function).

compute_window_features() is a pure function: it only reads its arguments and
returns a WindowFeature (or None). Only VALID readings are used (R-08).
Sliding the window every 10 minutes lives in features/sliding.py.
"""
from models.entities import WindowFeature
from timeutils import to_datetime


def mean_of(values):
    return sum(values) / len(values) if values else None


def peak_of(values):
    """Largest absolute value in the window."""
    return max(abs(value) for value in values) if values else None


def kurtosis_of(values):
    """Pearson kurtosis (a normal signal gives about 3).

    Needs 4+ values and some spread, otherwise it is undefined -> None.
    """
    if len(values) < 4:
        return None

    average = mean_of(values)
    m2 = sum((value - average) ** 2 for value in values) / len(values)
    if m2 == 0:
        return None

    m4 = sum((value - average) ** 4 for value in values) / len(values)
    return m4 / (m2 ** 2)


def slope_per_hour(readings):
    """Least-squares slope in units per hour (temperature_slope: deg C/hour)."""
    points = [(to_datetime(r.ts), r.value) for r in readings if r.valid]
    if len(points) < 2:
        return None

    start = min(time for time, _ in points)
    xs = [(time - start).total_seconds() / 3600 for time, _ in points]
    ys = [value for _, value in points]

    x_mean = mean_of(xs)
    y_mean = mean_of(ys)
    denominator = sum((x - x_mean) ** 2 for x in xs)
    if denominator == 0:
        return None

    numerator = sum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys))
    return numerator / denominator


def _values(readings):
    return [reading.value for reading in readings if reading.valid]


def compute_window_features(asset_id, window_end, vibration, temperature, current):
    """Steps (TDD section 15, F-02):
    1. keep only valid readings          2. vibration_rms  = mean
    3. vibration_peak = max |value|      4. vibration_kurtosis
    5. temperature_mean + slope (deg C/hour)   6. current_mean
    Returns None when the window has no valid vibration reading.
    """
    vibration_values = _values(vibration)
    if not vibration_values:
        return None

    return WindowFeature(
        asset_id,
        to_datetime(window_end).isoformat(),
        mean_of(vibration_values),
        peak_of(vibration_values),
        kurtosis_of(vibration_values),
        mean_of(_values(temperature)),
        slope_per_hour(temperature),
        mean_of(_values(current)),
        None,                      # anomaly_score is filled in by F-04
    )
