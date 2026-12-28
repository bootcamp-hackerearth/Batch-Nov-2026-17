"""Typed input validators shared by the Sprint 1 CLI."""
from datetime import datetime
from .exceptions import InputValidationError

ALLOWED_INDICATORS = {"vibration_rms", "temperature", "current"}


def validate_indicator(value: str) -> str:
    indicator = value.strip()
    if indicator not in ALLOWED_INDICATORS:
        raise InputValidationError("Indicator must be vibration_rms, temperature or current")
    return indicator


def parse_cli_datetime(value: str) -> datetime:
    try:
        return datetime.fromisoformat(value.strip())
    except (AttributeError, TypeError, ValueError) as exc:
        raise InputValidationError("Use YYYY-MM-DD HH:MM:SS for date/time") from exc


def validate_time_range(start: datetime, end: datetime) -> None:
    if start > end:
        raise InputValidationError("Start time must not be after end time")
