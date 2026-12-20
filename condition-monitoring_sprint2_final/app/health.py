"""Sensor and asset health (F-06, R-04, BR-04): silent is never shown as healthy."""
from datetime import timedelta

from flask import current_app
from sqlalchemy import func

from app.data import PHYSICAL_RANGE
from app.extensions import db
from app.models import Alert, Asset, Sensor, SensorReading


def sensor_statuses():
    """[{sensor_id, asset_id, last_reading_time, status}] at the configured as-of time."""
    as_of = current_app.config["AS_OF_TIME"]
    limit = timedelta(minutes=current_app.config["SILENT_MINUTES"])

    result = []
    for sensor in Sensor.query.order_by(Sensor.sensor_id):
        low, high = PHYSICAL_RANGE[sensor.indicator]
        # latest valid reading at or before the as-of time (NULL and out-of-range are skipped)
        last = (db.session.query(func.max(SensorReading.reading_time))
                .filter(SensorReading.sensor_id == sensor.sensor_id,
                        SensorReading.reading_time <= as_of,
                        SensorReading.value.between(low, high))
                .scalar())
        silent = last is None or as_of - last > limit
        result.append({"sensor_id": sensor.sensor_id, "asset_id": sensor.asset_id,
                       "last_reading_time": last.isoformat() if last else None,
                       "status": "silent" if silent else "ok"})
    return result


def asset_health():
    """[{asset_id, ..., health}]: silent if any sensor is silent (or it has none), watch if an alert is open, else ok."""
    statuses = sensor_statuses()
    silent_assets = {s["asset_id"] for s in statuses if s["status"] == "silent"}
    assets_with_sensors = {s["asset_id"] for s in statuses}
    watched_assets = {a.asset_id for a in Alert.query.filter_by(status="open")}

    result = []
    for asset in Asset.query.order_by(Asset.asset_id):
        if asset.asset_id in silent_assets or asset.asset_id not in assets_with_sensors:
            health = "silent"                      # a silent sensor, or no sensor at all
        elif asset.asset_id in watched_assets:
            health = "watch"
        else:
            health = "ok"
        result.append({"asset_id": asset.asset_id, "name": asset.name, "asset_class": asset.asset_class,
                       "criticality": asset.criticality, "zone": asset.zone, "health": health})
    return result
