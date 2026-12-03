
from datetime import datetime

from models.entities import Reading, Sensor
from ingest.validity import is_reading_valid


def ingest_reading(
    sensor_id: str,
    timestamp: datetime,
    value: float,
    sensors: list[Sensor]
) -> Reading:
    """
    Ingest one sensor reading.

    Valid readings are stored with valid=True.
    Invalid readings are retained with valid=False.
    """

    sensor = next(
        (
            item for item in sensors
            if item.sensor_id == sensor_id
        ),
        None
    )

    if sensor is None:
        raise ValueError(f"Unknown sensor ID: {sensor_id}")

    valid = is_reading_valid(value, sensor)

    return Reading(
        sensor_id=sensor_id,
        ts=timestamp,
        value=value,
        valid=valid
    )
