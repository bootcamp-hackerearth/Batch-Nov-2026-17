"""Batch ingestion functions."""

from typing import Iterable, Iterator
from models.entities import Reading
from ingest.validity import validate_reading
from storage import load_records, save_records


def reading_batch(readings: Iterable[Reading]) -> Iterator[Reading]:
    """Yield validated readings one at a time instead of making another list."""
    for reading in readings:
        yield validate_reading(reading)
        
def ingest_readings(readings: Iterable[Reading]) -> tuple[int, int]:
    existing = load_records("readings")
    accepted = 0
    invalid = 0
    for reading in reading_batch(readings):
        existing.append({
            "sensor_id": reading.sensor_id,
            "asset_id": reading.asset_id,
            "indicator": reading.indicator,
            "ts": reading.ts,
            "value": reading.value,
            "valid": reading.valid,
        })
        if reading.valid:
            accepted += 1
        else:
            invalid += 1
    save_records("readings", existing)
    return accepted, invalid
