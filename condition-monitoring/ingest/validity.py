"""Physical-range validation for incoming sensor readings."""

from models.entities import Reading


class InvalidReadingError(ValueError):
    """Raised when a reading has an invalid value or indicator."""


VALID_INDICATORS = {"vibration_rms", "temperature", "current"}


def is_valid_reading(reading: Reading) -> bool:
    from math import isfinite
    if not isfinite(reading.value):
        return False
    if reading.indicator not in VALID_INDICATORS:
        return False
    if reading.indicator == "vibration_rms":
        return 0 <= reading.value <= 100
    if reading.indicator == "temperature":
        return -20 <= reading.value <= 150
    return reading.value >= 0


def validate_reading(reading: Reading) -> Reading:
    reading.valid = is_valid_reading(reading)
    return reading
