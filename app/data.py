"""Read layer (F-01, R-07)."""
from sqlalchemy import select

from .models import Reading, Sensor

RANGES = {"vibration_rms": (0, 100), "temperature": (-20, 150), "current": (0, 500)}


def is_valid(indicator, value):
    low, high = RANGES[indicator]
    return value is not None and low <= value <= high


def read_readings(db, asset_id, indicator, start=None, end=None, *, sensor_id=None):
    """Return valid and invalid readings in time order, optionally for one sensor."""
    query = (select(Reading.reading_time, Reading.value)
             .join(Sensor, Sensor.sensor_id == Reading.sensor_id)
             .where(Sensor.asset_id == asset_id, Sensor.indicator == indicator)
             .order_by(Reading.reading_time))
    if sensor_id is not None:
        query = query.where(Reading.sensor_id == sensor_id)
    if start:
        query = query.where(Reading.reading_time >= start)
    if end:
        query = query.where(Reading.reading_time <= end)
    valid, invalid = [], []
    for time, value in db.execute(query):
        if is_valid(indicator, value):
            valid.append((time, float(value)))
        else:
            invalid.append(time)
    return valid, invalid
