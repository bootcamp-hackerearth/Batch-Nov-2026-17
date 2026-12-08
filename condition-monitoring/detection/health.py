
"""Detect silent and stuck sensors."""

from datetime import datetime, timedelta

from config import SILENT_MINUTES, STUCK_MINUTES


def check_sensor_health(
    readings: list[dict],
    now: datetime | None = None
) -> list[str]:
    """Return sensor health issues based on its valid readings."""

    now = now or datetime.now()

    # Ignore invalid readings
    valid_readings = [
        item for item in readings
        if item.get("valid", True)
    ]

    # No valid readings means the sensor is silent
    if not valid_readings:
        return ["sensor_silent"]

    # Parse and sort readings by timestamp
    parsed = sorted(
        [
            (
                datetime.fromisoformat(item["ts"]),
                float(item["value"])
            )
            for item in valid_readings
        ],
        key=lambda item: item[0]
    )

    latest_time = parsed[-1][0]
    issues = []

    # 1. Check whether the sensor is silent
    if now - latest_time >= timedelta(minutes=SILENT_MINUTES):
        issues.append("sensor_silent")

    # 2. Check the latest consecutive sequence of identical values
    latest_value = parsed[-1][1]
    same_value_readings = []

    for timestamp, value in reversed(parsed):
        if value == latest_value:
            same_value_readings.append(timestamp)
        else:
            break

    if len(same_value_readings) >= 2:
        first_same_time = same_value_readings[-1]
        duration = latest_time - first_same_time

        if duration >= timedelta(minutes=STUCK_MINUTES):
            issues.append("sensor_stuck")

    return issues
