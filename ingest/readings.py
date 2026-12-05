"""F-01: Sensor data ingestion (vibration RMS, temperature, motor current)."""
from bisect import bisect_right, insort

from errors import InvalidReadingError
from ingest.validity import is_valid_reading
from models.entities import Reading
from timeutils import to_datetime


def build_reading(sensor, ts, value):
    """Create a Reading and set its valid flag (R-08)."""
    try:
        parsed = to_datetime(ts)
    except ValueError as error:
        raise InvalidReadingError(str(error)) from error

    # BUG-006: "2026-12-03 08:00" has no time zone; it would crash later when
    # compared with normal readings, so reject it here.
    if parsed.tzinfo is None:
        raise InvalidReadingError(
            f"Timestamp needs a time zone offset, e.g. 2026-12-03T08:00:00+05:30 (got {ts!r})"
        )

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InvalidReadingError(f"Value is not a number: {value!r}")

    return Reading(
        sensor.sensor_id,
        parsed.isoformat(),
        value,
        is_valid_reading(sensor.indicator, value),
    )


def _by_time(row):
    return row[0]


class ReadingStore:
    """In-memory time series per sensor; primary key is (sensor_id, ts)."""

    def __init__(self):
        self._rows = {}      # sensor_id -> sorted list of (datetime, Reading)
        self._keys = set()

    def add(self, reading):
        """Store a reading. Returns False if (sensor_id, ts) already exists."""
        key = reading.get_primary_key()
        if key in self._keys:
            return False

        self._keys.add(key)
        rows = self._rows.setdefault(reading.sensor_id, [])
        insort(rows, (to_datetime(reading.ts), reading), key=_by_time)
        return True

    def sensor_ids(self):
        return sorted(self._rows)

    def count(self, sensor_id=None):
        if sensor_id is not None:
            return len(self._rows.get(sensor_id, []))
        return len(self._keys)

    def first_timestamp(self, sensor_id):
        rows = self._rows.get(sensor_id)
        return rows[0][0] if rows else None

    def last_timestamp(self, sensor_id):
        """Time of the newest reading of any kind (valid or not)."""
        rows = self._rows.get(sensor_id)
        return rows[-1][0] if rows else None

    def get(self, sensor_id, start=None, end=None, only_valid=True):
        """Readings with start < ts <= end. Invalid readings are skipped (R-08)."""
        rows = self._rows.get(sensor_id, [])

        low = 0 if start is None else bisect_right(rows, start, key=_by_time)
        high = len(rows) if end is None else bisect_right(rows, end, key=_by_time)

        readings = [reading for _, reading in rows[low:high]]
        if only_valid:
            readings = [reading for reading in readings if reading.valid]
        return readings


def ingest_batch(store, sensors_by_id, raw_rows):
    """Ingest rows like {"sensor_id": "S001", "ts": "...", "value": 4.2}.

    Unknown sensors are not stored (API will answer 422 for these).
    """
    summary = {
        "received": len(raw_rows),
        "accepted": 0,
        "stored_invalid": 0,
        "duplicates": 0,
        "rejected": 0,
        "unknown_sensors": [],
    }

    for row in raw_rows:
        sensor_id = str(row.get("sensor_id", "")).strip().upper()
        sensor = sensors_by_id.get(sensor_id)

        if sensor is None:
            summary["unknown_sensors"].append(sensor_id)
            continue

        try:
            reading = build_reading(sensor, row.get("ts"), row.get("value"))
        except InvalidReadingError:
            summary["rejected"] += 1
            continue

        if not store.add(reading):
            summary["duplicates"] += 1
            continue

        summary["accepted"] += 1
        if not reading.valid:
            summary["stored_invalid"] += 1

    return summary


def check_sample_rate(readings, max_gap_seconds=1.0):
    """F-01: True when the readings arrive at 1 Hz or better (no gap > 1 s)."""
    if len(readings) < 2:
        return False

    times = sorted(to_datetime(reading.ts) for reading in readings)
    for earlier, later in zip(times, times[1:]):
        if (later - earlier).total_seconds() > max_gap_seconds:
            return False
    return True