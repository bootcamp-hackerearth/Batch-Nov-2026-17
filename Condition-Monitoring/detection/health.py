
"""Sensor silence and stuck-value checks."""

from datetime import datetime, timedelta
from statistics import pstdev
from typing import Iterable

from config import SETTINGS
from models.entities import Reading


def sensor_health(readings: Iterable[Reading], now: datetime | None = None) -> str:
    current = now or datetime.now()

    valid = sorted(
        (
            r for r in readings
            if r.valid and r.timestamp <= current
        ),
        key=lambda r: r.timestamp
    )

    if not valid:
        return "NO DATA"

    if current - valid[-1].timestamp > timedelta(minutes=SETTINGS.silent_minutes):
        return "SILENT"

    recent = [
        r.value
        for r in valid
        if current - r.timestamp <= timedelta(minutes=SETTINGS.stuck_minutes)
    ]

    if len(recent) >= 3 and pstdev(recent) == 0:
        return "STUCK"

    return "HEALTHY"
