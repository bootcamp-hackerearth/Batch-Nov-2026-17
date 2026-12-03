"""R-08 Invalid reading validation (F-01 limits) before feature/alert processing."""
from __future__ import annotations

import math
from typing import Iterable, Optional

from entities import Reading, Sensor


def validate_reading(reading: Reading, sensor: Optional[Sensor] = None) -> Reading:
    """Set reading.valid to False if value is non-finite or outside physical F-01 bounds."""
    if isinstance(reading.value, bool) or not isinstance(reading.value, (int, float)):
        reading.valid = False
        return reading

    val = float(reading.value)
    if not math.isfinite(val):
        reading.valid = False
        return reading

    indicator = sensor.indicator if sensor is not None else None
    if indicator == "vibration_rms" and val < 0.0:
        reading.valid = False
        return reading
    if indicator == "current" and val < 0.0:
        reading.valid = False
        return reading
    if indicator == "temperature" and (val < -50.0 or val > 250.0):
        reading.valid = False
        return reading

    reading.valid = True
    return reading


def filter_valid_readings(
    readings: Iterable[Reading],
    sensors_by_id: Optional[dict[str, Sensor]] = None,
) -> list[Reading]:
    """Validate readings and return only those marked valid=True."""
    valid: list[Reading] = []
    for r in readings:
        sensor = sensors_by_id.get(r.sensor_id) if sensors_by_id else None
        checked = validate_reading(r, sensor=sensor)
        if checked.valid:
            valid.append(checked)
    return valid