"""F-01: ingest validated readings and prevent duplicate sensor timestamps."""
from collections.abc import Iterable, Iterator
from datetime import datetime, timezone, timedelta
from uuid import uuid4
from .validity import validate_reading
from ..storage import load_records, save_records


def reading_batch(readings: Iterable[dict]) -> Iterator[dict]:
    for reading in readings:
        yield validate_reading(reading)


def ingest_readings(readings: Iterable[dict]) -> tuple[int, int]:
    stored = load_records("readings")
    accepted = invalid = 0
    known = {(r["sensor_id"], r["ts"]) for r in stored}
    required = {"sensor_id", "asset_id", "indicator", "ts", "value"}

    for item in reading_batch(readings):
        if not required.issubset(item):
            invalid += 1
            continue
        key = (item["sensor_id"], item["ts"])
        if key in known:
            invalid += 1
            continue
        item.setdefault("reading_id", str(uuid4()))
        if item.get("valid", False):
            accepted += 1
        else:
            invalid += 1
        stored.append(item)
        known.add(key)

    save_records("readings", stored)
    return accepted, invalid


def make_reading(sensor_id: str, asset_id: str, indicator: str,
                 value: float, minutes_ago: int = 0,
                 now: datetime | None = None) -> dict:
    current = now or datetime.now(timezone.utc)
    ts = current - timedelta(minutes=minutes_ago)
    return {"sensor_id": sensor_id, "asset_id": asset_id,
            "indicator": indicator, "value": value, "ts": ts.isoformat()}
