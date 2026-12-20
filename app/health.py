"""Sensor and asset health (F-06, R-04)."""
from datetime import timedelta

from sqlalchemy import and_, func, or_, select

from .config import Settings
from .data import RANGES
from .models import Alert, Asset, Reading, Sensor


def _last_valid_times(db, as_of):
    """{sensor_id: latest valid reading_time <= as_of}, as one grouped query.

    "Valid" is the same range test as data.is_valid, so a sensor that only sends
    out-of-range or empty values still counts as silent.
    """
    valid = or_(*[and_(Sensor.indicator == name, Reading.value.between(low, high))
                  for name, (low, high) in RANGES.items()])
    query = (select(Reading.sensor_id, func.max(Reading.reading_time))
             .join(Sensor, Sensor.sensor_id == Reading.sensor_id)
             .where(Reading.reading_time <= as_of, valid)
             .group_by(Reading.sensor_id))
    return dict(db.execute(query).all())


def sensor_health(db, as_of, settings=None):
    silent_after = timedelta(minutes=(settings or Settings()).silent_minutes)
    last_times = _last_valid_times(db, as_of)
    result = []
    for s in db.scalars(select(Sensor).order_by(Sensor.sensor_id)).all():
        last = last_times.get(s.sensor_id)
        silent = last is None or as_of - last > silent_after
        result.append({"sensor_id": s.sensor_id, "asset_id": s.asset_id,
                       "last_reading_time": last, "status": "silent" if silent else "ok"})
    return result


def asset_health(db, as_of, settings=None):
    sensors = sensor_health(db, as_of, settings)
    monitored = {s["asset_id"] for s in sensors}
    silent = {s["asset_id"] for s in sensors if s["status"] == "silent"}
    watch = set(db.scalars(select(Alert.asset_id).where(Alert.status == "open")))

    result = []
    for a in db.scalars(select(Asset).order_by(Asset.asset_id)):
        # Without registered sensors, the asset has no monitoring data.
        if a.asset_id not in monitored or a.asset_id in silent:
            health = "silent"
        elif a.asset_id in watch:
            health = "watch"
        else:
            health = "ok"
        result.append({"asset_id": a.asset_id, "name": a.name, "health": health})
    return result
