"""Detect silent and stuck sensors."""

from datetime import datetime, timedelta
import config
from config import (
    SILENT_MINUTES,
    STUCK_MINUTES,
    AUTO_CLOSE_HOURS,
)


def check_sensor_health(
    readings: list[dict],
    now: datetime | None = None,
    registered_at: datetime | None = None,
) -> list[str]:

    now = now or datetime.now()

    # Ignore readings dated after the health check.
    parsed = sorted(
        [
            (
                datetime.fromisoformat(item["ts"]),
                float(item["value"]),
                item.get("valid", True),
            )
            for item in readings
            if datetime.fromisoformat(item["ts"]) <= now
        ],
        key=lambda item: item[0],
    )

    # A sensor without readings is silent only after
    # the required time has passed since registration.
    if not parsed:
        if (
            registered_at is not None
            and now - registered_at
            >= timedelta(minutes=SILENT_MINUTES)
        ):
            return ["sensor_silent"]

        return []

    # All received readings count for communication health.
    latest_time = parsed[-1][0]

    if now - latest_time >= timedelta(minutes=SILENT_MINUTES):
        return ["sensor_silent"]

    # Only valid measurements establish stuck behaviour.
    valid_readings = [
        (stamp, value)
        for stamp, value, valid in parsed
        if valid
    ]

    if len(valid_readings) < 2:
        return []

    latest_valid_time, last_value = valid_readings[-1]
    first_time = latest_valid_time

    for stamp, value in reversed(valid_readings[:-1]):

        if value != last_value:
            break

        if first_time - stamp > timedelta(seconds=config.SAMPLE_INTERVAL_SECONDS):
            break

        first_time = stamp

    if (
        now - latest_valid_time < timedelta(minutes=SILENT_MINUTES)
        and latest_valid_time - first_time
        >= timedelta(minutes=STUCK_MINUTES)
    ):
        return ["sensor_stuck"]

    return []


def has_recovered_for_24_hours(
    readings: list[dict],
    raised_at: datetime,
    now: datetime,
) -> bool:
    """Check for 24 hours of continuous normal sensor operation."""

    recovery_duration = timedelta(hours=AUTO_CLOSE_HOURS)
    required_start = now - recovery_duration

    # Recovery must occur after the alert was raised.
    if required_start < raised_at:
        return False

    parsed = sorted(
        [
            (
                datetime.fromisoformat(row["ts"]),
                float(row["value"]),
                row.get("valid", True),
            )
            for row in readings
            if raised_at < datetime.fromisoformat(row["ts"]) <= now
        ],
        key=lambda item: item[0],
    )

    if not parsed:
        return False

    normal_since = None
    previous_time = None
    previous_value = None
    constant_since = None

    for stamp, value, valid in parsed:

        # Invalid measurements cannot establish normal operation.
        if not valid:
            normal_since = None
            previous_time = None
            previous_value = None
            constant_since = None
            continue

        # Missing readings interrupt demonstrated recovery.
        if (
            previous_time is None
            or stamp - previous_time > timedelta(seconds=config.SAMPLE_INTERVAL_SECONDS)
        ):
            normal_since = stamp
            constant_since = stamp

        elif value != previous_value:
            constant_since = stamp

            if normal_since is None:
                normal_since = stamp

        # Identical measurements for 60 minutes
        # indicate stuck behaviour.
        if (
            constant_since is not None
            and stamp - constant_since
            >= timedelta(minutes=STUCK_MINUTES)
        ):
            normal_since = None

        previous_time = stamp
        previous_value = value

    if normal_since is None or previous_time is None:
        return False

    # Require current evidence of continuous operation.
    if now - previous_time > timedelta(seconds=config.SAMPLE_INTERVAL_SECONDS):
        return False

    return previous_time - normal_since >= recovery_duration