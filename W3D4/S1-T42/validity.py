"""Physical range and reference validation for sensor readings."""
from ..config import VALID_RANGES

def validate_reading(reading: dict) -> dict:
    result = dict(reading)
    indicator = result.get("indicator")
    value = result.get("value")
    if indicator not in VALID_RANGES:
        result["valid"] = False
        result["invalid_reason"] = "unsupported_indicator"
        return result
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        result["valid"] = False
        result["invalid_reason"] = "value_not_numeric"
        return result
    low, high = VALID_RANGES[indicator]
    result["value"] = numeric
    result["valid"] = low <= numeric <= high
    if not result["valid"]:
        result["invalid_reason"] = "outside_physical_range"
    return result
