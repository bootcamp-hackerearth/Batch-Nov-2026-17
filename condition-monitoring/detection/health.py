"""Detect silent and stuck sensors."""

from datetime import datetime, timedelta
from config import SILENT_MINUTES, STUCK_MINUTES


def check_sensor_health(readings: list[dict], now: datetime | None = None) -> list[str]:
    if not readings:
        return ["sensor_silent"]
    now = now or datetime.now()
    parsed = sorted(
        [(datetime.fromisoformat(item["ts"]), float(item["value"])) for item in readings],
        key=lambda item: item[0],
    )
    latest_time = parsed[-1][0]
    alerts = []
    if now - latest_time >= timedelta(minutes=SILENT_MINUTES):
        alerts.append("sensor_silent")

    if len(parsed) >= 2:
        first_time, first_value = parsed[0]
        same_value = all(value == first_value for _, value in parsed)
        if same_value and latest_time - first_time >= timedelta(minutes=STUCK_MINUTES):
            alerts.append("sensor_stuck")
    return alerts
