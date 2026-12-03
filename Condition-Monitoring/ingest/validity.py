"""Input validation for incoming sensor readings."""
from exceptions.custom_exceptions import ValidationError

VALID_RANGES = {
    "vibration_rms": (0.0, 100.0),
    "bearing_temperature": (-20.0, 150.0),
    "motor_current": (0.0, 1000.0),
}

def validate_reading(indicator: str, value: float) -> bool:
    key = indicator.strip().lower()
    if key not in VALID_RANGES:
        raise ValidationError(f"Unsupported indicator: {indicator}")
    low, high = VALID_RANGES[key]
    if not low <= value <= high:
        raise ValidationError(f"{key} must be between {low} and {high}")
    return True
