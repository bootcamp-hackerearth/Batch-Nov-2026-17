"""CSV persistence for Sprint 1 readings.

The MySQL database remains the source of truth in Sprint 2. These helpers let
Sprint 1 demonstrate durable CSV export/import independently.
"""
import csv
from datetime import datetime
from pathlib import Path
from typing import Dict, Tuple

from app.extensions import db
from app.models import Sensor, SensorReading

DEFAULT_CSV = Path("data/readings_export.csv")
FIELDS = ["sensor_id", "reading_time", "value"]


def export_readings(path: Path = DEFAULT_CSV) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = SensorReading.query.order_by(
        SensorReading.sensor_id, SensorReading.reading_time
    ).all()
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow({
                "sensor_id": row.sensor_id,
                "reading_time": row.reading_time.isoformat(sep=" "),
                "value": "" if row.value is None else str(row.value),
            })
    return len(rows)


def import_readings(path: Path = DEFAULT_CSV) -> Dict[str, int]:
    """Import CSV rows, skipping unknown sensors, invalid values and duplicates."""
    if not path.exists():
        return {"imported": 0, "skipped": 0, "missing_file": 1}
    imported = skipped = 0
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or not set(FIELDS).issubset(reader.fieldnames):
            raise ValueError("CSV must contain sensor_id, reading_time and value columns")
        for item in reader:
            try:
                sensor_id = item["sensor_id"].strip()
                if db.session.get(Sensor, sensor_id) is None:
                    skipped += 1
                    continue
                timestamp = datetime.fromisoformat(item["reading_time"].strip())
                raw_value = item["value"].strip()
                value = float(raw_value) if raw_value else None
                exists = SensorReading.query.filter_by(
                    sensor_id=sensor_id, reading_time=timestamp
                ).first()
                if exists:
                    skipped += 1
                    continue
                db.session.add(SensorReading(
                    sensor_id=sensor_id, reading_time=timestamp, value=value
                ))
                imported += 1
            except (ValueError, TypeError, KeyError, AttributeError):
                skipped += 1
    db.session.commit()
    return {"imported": imported, "skipped": skipped, "missing_file": 0}
