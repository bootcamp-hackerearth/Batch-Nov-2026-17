"""Reading validation (database-independent logic)."""
RANGES = {"vibration_rms": (0, 100), "temperature": (-20, 150), "current": (0, 500)}


def is_valid(indicator, value):
    low, high = RANGES[indicator]
    return value is not None and low <= value <= high
