"""F-06 Sensor health and R-04: silent after 30 min, stuck after 60 min.

Missing data is never treated as normal: a sensor with no readings is silent.
"""
from datetime import timedelta

import config
from detection.alerts import new_alert
from timeutils import to_datetime


def silent_sensor_alert(sensor, last_reading_ts, now, silent_minutes=None):
    """sensor_silent alert when nothing arrived for 30 minutes (or ever)."""
    if silent_minutes is None:
        silent_minutes = config.SILENT_MINUTES

    if last_reading_ts is not None:
        waited = to_datetime(now) - to_datetime(last_reading_ts)
        if waited < timedelta(minutes=silent_minutes):
            return None

    return new_alert(sensor.asset_id, "sensor_silent", sensor.indicator, now)


def stuck_sensor_alert(sensor, readings, stuck_minutes=None):
    """sensor_stuck alert when the value stayed identical for 60 minutes."""
    if stuck_minutes is None:
        stuck_minutes = config.STUCK_MINUTES

    points = sorted(
        ((to_datetime(r.ts), r.value) for r in readings if r.valid),
        key=lambda point: point[0],
    )
    if len(points) < 2:
        return None

    latest_time, latest_value = points[-1]
    earliest_same = latest_time
    for moment, value in reversed(points):
        if value != latest_value:
            break
        earliest_same = moment

    if latest_time - earliest_same >= timedelta(minutes=stuck_minutes):
        return new_alert(sensor.asset_id, "sensor_stuck", sensor.indicator, latest_time)
    return None


def check_sensor_health(sensors, store, now):
    """Run the silent and stuck checks for every sensor of an asset."""
    alerts = []
    for sensor in sensors:
        silent = silent_sensor_alert(sensor, store.last_timestamp(sensor.sensor_id), now)
        if silent is not None:
            alerts.append(silent)
            continue

        stuck = stuck_sensor_alert(sensor, store.get(sensor.sensor_id, end=to_datetime(now)))
        if stuck is not None:
            alerts.append(stuck)
    return alerts
