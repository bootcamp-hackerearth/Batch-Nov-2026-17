"""F-06/R-04: detect sensors that stop reporting or repeat one value."""
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from ..config import SILENT_MINUTES, STUCK_MINUTES


def _parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def check_sensor_health(readings: list[dict],
                        now: datetime | None = None) -> list[dict]:
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None:
        current = current.replace(tzinfo=timezone.utc)

    by_sensor: dict[str, list[dict]] = defaultdict(list)
    for reading in readings:
        if reading.get("valid", True) and reading.get("sensor_id") and reading.get("ts"):
            by_sensor[reading["sensor_id"]].append(reading)

    alerts = []
    for sensor_id, items in by_sensor.items():
        try:
            ordered = sorted(items, key=lambda item: _parse_time(item["ts"]))
        except (TypeError, ValueError):
            continue
        latest = _parse_time(ordered[-1]["ts"])
        if current - latest >= timedelta(minutes=SILENT_MINUTES):
            alerts.append({"sensor_id": sensor_id, "type": "sensor_silent",
                           "raised_at": current.isoformat()})
            continue

        # Walk backwards through the latest uninterrupted run of identical values.
        latest_value = float(ordered[-1]["value"])
        same_value_run = []
        for item in reversed(ordered):
            if float(item["value"]) != latest_value:
                break
            same_value_run.append(item)
        if len(same_value_run) >= 2:
            first_time = _parse_time(same_value_run[-1]["ts"])
            last_time = _parse_time(same_value_run[0]["ts"])
            if last_time - first_time >= timedelta(minutes=STUCK_MINUTES):
                alerts.append({"sensor_id": sensor_id, "type": "sensor_stuck",
                               "raised_at": current.isoformat()})
    return alerts
