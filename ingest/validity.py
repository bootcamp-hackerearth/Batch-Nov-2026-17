"""F-01 / R-08: validity rules for raw sensor readings.

Vibration below 0 or above 100 mm/s and temperature below -20 or above 150 deg C
are stored as invalid and are excluded from features and alerts.
"""
import math

VALID_RANGES = {
    "vibration_rms": (0.0, 100.0),
    "temperature": (-20.0, 150.0),
}


def is_valid_reading(indicator, value):
    """Return True when the value is a real number inside the allowed range."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    if math.isnan(value) or math.isinf(value):
        return False

    limits = VALID_RANGES.get(indicator)
    if limits is None:          # no range defined for this indicator (current)
        return True

    low, high = limits
    return low <= value <= high
