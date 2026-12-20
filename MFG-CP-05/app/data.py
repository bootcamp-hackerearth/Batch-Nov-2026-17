"""Database read layer for sensor readings and invalid-reading counts (F-01/R-07).

This module centralizes the reading retrieval/validation operation used by the
threshold and trend rules. Invalid rows remain stored; they are excluded from
analysis and counted in the returned invalid count.
"""
from .extensions import db
from .models import Sensor, SensorReading

RANGES = {
    "vibration_rms": (0, 100),
    "temperature": (-20, 150),
    "current": (0, 500),
}


def read_sensor_readings(sensor_id, start=None, end=None):
    """Return (valid_readings, invalid_count) for one sensor and time window."""
    query = SensorReading.query.filter_by(sensor_id=sensor_id)
    if start is not None:
        query = query.filter(SensorReading.reading_time >= start)
    if end is not None:
        query = query.filter(SensorReading.reading_time <= end)
    rows = query.order_by(SensorReading.reading_time.asc()).all()
    sensor = db.session.get(Sensor, sensor_id)
    if sensor is None:
        return [], len(rows)
    low, high = RANGES.get(sensor.indicator, (float("-inf"), float("inf")))
    valid = [row for row in rows if row.value is not None and low <= float(row.value) <= high]
    return valid, len(rows) - len(valid)


# Backward-compatible name used by the rule implementation.
valid_readings = read_sensor_readings
