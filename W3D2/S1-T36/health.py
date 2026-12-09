"""F-06/R-04: detect silent and stuck sensors."""
from datetime import datetime, timedelta, timezone
from collections import defaultdict
from ..config import SILENT_MINUTES, STUCK_MINUTES

def check_sensor_health(readings: list[dict], now: datetime | None = None) -> list[dict]:
    current = now or datetime.now(timezone.utc)
    by_sensor = defaultdict(list)
    for reading in readings:
        by_sensor[reading["sensor_id"]].append(reading)
    alerts = []
    for sensor_id, items in by_sensor.items():
        items.sort(key=lambda r: datetime.fromisoformat(r["ts"].replace("Z","+00:00")))
        latest = datetime.fromisoformat(items[-1]["ts"].replace("Z","+00:00"))
        if current - latest >= timedelta(minutes=SILENT_MINUTES):
            alerts.append({"sensor_id":sensor_id, "type":"sensor_silent",
                           "raised_at":current.isoformat()})
            continue
        # Stuck is checked over the configured observation interval.
        cutoff = current - timedelta(minutes=STUCK_MINUTES)
        recent = [r for r in items if datetime.fromisoformat(r["ts"].replace("Z","+00:00")) >= cutoff]
        if len(recent) >= 2:
            times = [datetime.fromisoformat(r["ts"].replace("Z","+00:00")) for r in recent]
            values = [r["value"] for r in recent]
            if max(times)-min(times) >= timedelta(minutes=STUCK_MINUTES) and len(set(values)) == 1:
                alerts.append({"sensor_id":sensor_id, "type":"sensor_stuck",
                               "raised_at":current.isoformat()})
    return alerts
