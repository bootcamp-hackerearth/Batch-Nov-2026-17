"""Repeatable sensor and asset health calculation (F-06/R-04)."""
from datetime import timedelta
from .models import Asset, Sensor, SensorReading, Alert
from .config import setting


def sensor_health(as_of):
    sensors_output = []
    by_asset = {}
    for sensor in Sensor.query.order_by(Sensor.sensor_id).all():
        latest = SensorReading.query.filter(
            SensorReading.sensor_id == sensor.sensor_id,
            SensorReading.reading_time <= as_of,
        ).order_by(SensorReading.reading_time.desc()).first()
        is_silent = latest is None or (as_of - latest.reading_time) > timedelta(minutes=setting("SILENT_MINUTES"))
        item = {
            "sensor_id": sensor.sensor_id,
            "asset_id": sensor.asset_id,
            "indicator": sensor.indicator,
            "last_reading_time": latest.reading_time.isoformat(sep=" ") if latest else None,
            "latest_reading_time": latest.reading_time.isoformat(sep=" ") if latest else None,
            "status": "silent" if is_silent else "healthy",
        }
        sensors_output.append(item)
        by_asset.setdefault(sensor.asset_id, []).append(item)

    assets_output = []
    for asset in Asset.query.order_by(Asset.asset_id).all():
        asset_sensors = by_asset.get(asset.asset_id, [])
        has_silent_sensor = any(item["status"] == "silent" for item in asset_sensors)
        has_open_alert = Alert.query.filter_by(asset_id=asset.asset_id, status="open").first() is not None
        status = "silent" if has_silent_sensor else ("watch" if has_open_alert else "ok")
        assets_output.append({"asset_id": asset.asset_id, "name": asset.name, "health": status})
    return {"as_of": as_of.isoformat(sep=" "), "sensors": sensors_output, "assets": assets_output}
