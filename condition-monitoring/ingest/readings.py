"""Batch ingestion functions."""

from datetime import datetime
from math import isfinite
from typing import Iterable, Iterator
from models.entities import Reading
from ingest.validity import validate_reading
from storage import load_records, save_records


def reading_batch(readings: Iterable[Reading]) -> Iterator[Reading]:
    """Yield validated readings one at a time instead of making another list."""
    for reading in readings:
        if not isfinite(reading.value):
            raise ValueError("Reading must be finite")
        yield validate_reading(reading)


def ingest_readings(readings: Iterable[Reading]) -> tuple[int, int]:
    existing = load_records("readings")
    registry = {s["sensor_id"]: (a["asset_id"], s["indicator"]) for a in load_records("assets") for s in a.get("sensors", [])}
    seen = {(r["sensor_id"], datetime.fromisoformat(r["ts"])) for r in existing}
    accepted = 0
    invalid = 0
    for reading in reading_batch(readings):
        if registry.get(reading.sensor_id) != (reading.asset_id, reading.indicator):
            raise ValueError("Unknown sensor or mismatched asset/indicator")
        stamp = datetime.fromisoformat(reading.ts)
        key = (reading.sensor_id, stamp)
        if key in seen:
            continue
        seen.add(key)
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
