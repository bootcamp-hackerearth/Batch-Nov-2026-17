"""Validate sensor indicator, timestamp and physical reading range."""
from datetime import datetime
from ..config import VALID_RANGES


def validate_reading(reading: dict) -> dict:
    """Return a copy with valid=True/False and an explanation when invalid."""
    result = dict(reading)
    indicator = result.get("indicator")
    if indicator not in VALID_RANGES:
        result.update(valid=False, invalid_reason="unsupported_indicator")
        return result

    try:
        numeric = float(result.get("value"))
    except (TypeError, ValueError):
        result.update(valid=False, invalid_reason="value_not_numeric")
        return result

    timestamp = result.get("ts")
    if timestamp is not None:
        if not isinstance(timestamp, str):
            result.update(value=numeric, valid=False, invalid_reason="timestamp_invalid")
            return result
        try:
            datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        except ValueError:
            result.update(value=numeric, valid=False, invalid_reason="timestamp_invalid")
            return result

    low, high = VALID_RANGES[indicator]
    result["value"] = numeric
    result["valid"] = low <= numeric <= high
    if not result["valid"]:
        result["invalid_reason"] = "outside_physical_range"
    else:
        result.pop("invalid_reason", None)
    return result
