"""Small helpers that build test data."""
from datetime import datetime, timedelta

from app.extensions import db
from app.models import Asset, Sensor, SensorReading, Threshold

START = datetime(2026, 6, 1, 0, 0, 0)


def add_thresholds():
    db.session.add_all([Threshold(indicator="vibration_rms", asset_class="II", limit_value=7.1),
                        Threshold(indicator="vibration_rms", asset_class="I", limit_value=4.5),
                        Threshold(indicator="temperature", asset_class="all", limit_value=85)])
    db.session.commit()


def add_asset(asset_id="A-1", asset_class="II", criticality="A"):
    """An asset with its 3 sensors: S-<asset>-VIB, -TMP and -CUR."""
    db.session.add(Asset(asset_id=asset_id, name=f"Machine {asset_id}", asset_class=asset_class,
                         criticality=criticality, zone="Zone 1"))
    db.session.add_all([Sensor(sensor_id=f"S-{asset_id}-VIB", asset_id=asset_id, indicator="vibration_rms", unit="mm/s"),
                        Sensor(sensor_id=f"S-{asset_id}-TMP", asset_id=asset_id, indicator="temperature", unit="C"),
                        Sensor(sensor_id=f"S-{asset_id}-CUR", asset_id=asset_id, indicator="current", unit="A")])
    db.session.commit()


def add_readings(sensor_id, values, start=START, step_minutes=10):
    """One reading every `step_minutes`; a value of None is a missing (NULL) reading."""
    for number, value in enumerate(values):
        db.session.add(SensorReading(sensor_id=sensor_id, reading_time=start + timedelta(minutes=step_minutes * number),
                                     value=value))
    db.session.commit()


def end_of(values, start=START):
    return start + timedelta(minutes=10 * (len(values) - 1))


def run(client, start, end):
    return client.post("/api/rules/run", json={"from": start.isoformat(), "to": end.isoformat()})
