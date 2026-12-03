from datetime import datetime, timedelta
from config import SILENT_MINUTES, STUCK_MINUTES


def check_sensor_health(readings, checked_at):
    if not readings:
        return None

    readings = sorted(
        readings,
        key=lambda reading: datetime.fromisoformat(reading.ts)
    )

    latest = readings[-1]
    latest_time = datetime.fromisoformat(latest.ts)

    if checked_at - latest_time >= timedelta(
        minutes=SILENT_MINUTES
    ):
        return "sensor_silent"

    if not latest.valid:
        return None

    stuck_since = latest_time

    for reading in reversed(readings):
        if not reading.valid or reading.value != latest.value:
            break

        stuck_since = datetime.fromisoformat(reading.ts)

    if latest_time - stuck_since >= timedelta(
        minutes=STUCK_MINUTES
    ):
        return "sensor_stuck"

    return None