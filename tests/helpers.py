"""Small builders shared by the tests."""
from datetime import datetime, timedelta, timezone

from ingest.validity import is_valid_reading
from models.entities import Asset, Reading, Sensor, WindowFeature

IST = timezone(timedelta(hours=5, minutes=30))
T0 = datetime(2026, 12, 3, 8, 0, tzinfo=IST)


def make_asset(machine_class="II", criticality="A", asset_id="A001"):
    return Asset(asset_id, "pump", machine_class, criticality, "2025-01-15")


def make_sensor(indicator="vibration_rms", sensor_id="S001", asset_id="A001"):
    unit = {"vibration_rms": "mm/s", "temperature": "C", "current": "A"}[indicator]
    return Sensor(sensor_id, asset_id, indicator, unit)


def series(sensor, values, start=T0, step_seconds=60):
    """One reading per step for each value."""
    return [
        Reading(
            sensor.sensor_id,
            (start + timedelta(seconds=i * step_seconds)).isoformat(),
            value,
            is_valid_reading(sensor.indicator, value),
        )
        for i, value in enumerate(values)
    ]


def make_feature(minute, vibration=3.0, temperature=60.0, score=None, asset_id="A001"):
    """A WindowFeature `minute` minutes after T0."""
    end = (T0 + timedelta(minutes=minute)).isoformat()
    return WindowFeature(asset_id, end, vibration, vibration + 1, 3.0,
                         temperature, 0.0, 12.0, score)


def features_every_10_min(vibrations=(), temperatures=(), scores=()):
    count = max(len(vibrations), len(temperatures), len(scores))
    features = []
    for i in range(count):
        features.append(make_feature(
            i * 10,
            vibrations[i] if i < len(vibrations) else 3.0,
            temperatures[i] if i < len(temperatures) else 60.0,
            scores[i] if i < len(scores) else None,
        ))
    return features
