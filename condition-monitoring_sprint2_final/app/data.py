"""Read layer (F-01): readings from the database, invalid ones excluded and counted (R-07)."""
from datetime import datetime, timezone

from flask import current_app
from sqlalchemy import select

from app.errors import ApiError
from app.extensions import db
from app.models import SensorReading, Threshold

# Physical range of each indicator (BRD F-01). Anything else is invalid.
PHYSICAL_RANGE = {
    "vibration_rms": (0, 100),    # mm/s
    "temperature": (-20, 150),    # deg C
    "current": (0, 500),          # A
}


def is_valid(indicator, value):
    """A reading is invalid when it is missing (NULL) or outside the physical range."""
    if value is None:
        return False
    low, high = PHYSICAL_RANGE[indicator]
    return low <= value <= high


def load_readings(sensor_id, indicator, start=None, end=None):
    """Read one sensor between two times (both included).

    Returns (valid, invalid): valid = [(time, value)] in time order,
    invalid = [time, ...] of the readings that were excluded."""
    query = (select(SensorReading.reading_time, SensorReading.value)
             .where(SensorReading.sensor_id == sensor_id)
             .order_by(SensorReading.reading_time))
    if start is not None:
        query = query.where(SensorReading.reading_time >= start)
    if end is not None:
        query = query.where(SensorReading.reading_time <= end)

    valid, invalid = [], []
    for reading_time, value in db.session.execute(query):
        value = None if value is None else float(value)
        if is_valid(indicator, value):
            valid.append((reading_time, value))
        else:
            invalid.append(reading_time)
    return valid, invalid


def load_limits():
    """The threshold table as {(indicator, asset_class): limit}."""
    return {(row.indicator, row.asset_class): float(row.limit_value) for row in Threshold.query.all()}


def limit_for(limits, indicator, asset_class):
    """Limit for an indicator and asset class. Current has no limit, so it never alerts (R-01).
    The threshold table decides; the .env values are only a fallback."""
    for key in ((indicator, asset_class), (indicator, "all")):
        if key in limits:
            return limits[key]
    config = current_app.config
    if indicator == "vibration_rms":
        return config["VIB_LIMIT_CLASS_I"] if asset_class == "I" else config["VIB_LIMIT_CLASS_II"]
    if indicator == "temperature":
        return config["TEMP_LIMIT"]
    return None


def parse_time(text, field):
    """'2026-06-12T08:00:00' (or with a space, or with a time zone) -> naive UTC datetime."""
    try:
        moment = datetime.fromisoformat(str(text).strip())
    except ValueError:
        raise ApiError(400, "invalid_input", f"'{field}' must be a date and time such as 2026-06-12T08:00:00")
    if moment.tzinfo is not None:
        moment = moment.astimezone(timezone.utc).replace(tzinfo=None)
    return moment
