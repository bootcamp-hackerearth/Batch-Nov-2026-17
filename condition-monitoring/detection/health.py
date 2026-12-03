"""F-06 / R-04 Sensor health: silent sensor (30 min) and stuck sensor (60 min)."""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Iterable, Optional

from config import SILENT_MINUTES, STUCK_MINUTES
from entities import Alert, Reading, Sensor


def _utc(ts: datetime) -> datetime:
    if ts.tzinfo is None:
        return ts.replace(tzinfo=timezone.utc)
    return ts.astimezone(timezone.utc)


def check_sensor_silent(
    sensor: Sensor,
    readings: Iterable[Reading],
    now: datetime,
    silent_minutes: int = SILENT_MINUTES,
) -> Optional[Alert]:
    """Return a 'sensor_silent' Alert if no reading arrived for at least `silent_minutes`."""
    now_utc = _utc(now)
    threshold = timedelta(minutes=silent_minutes)

    sensor_times = [_utc(r.ts) for r in readings if r.sensor_id == sensor.sensor_id]
    if not sensor_times:
        return Alert(
            alert_id=str(uuid.uuid4()),
            asset_id=sensor.asset_id,
            alert_type="sensor_silent",
            indicator=sensor.indicator,
            raised_at=now_utc,
            status="new",
        )

    latest_ts = max(sensor_times)
    if now_utc - latest_ts >= threshold:
        return Alert(
            alert_id=str(uuid.uuid4()),
            asset_id=sensor.asset_id,
            alert_type="sensor_silent",
            indicator=sensor.indicator,
            raised_at=now_utc,
            status="new",
        )
    return None


def check_sensor_stuck(
    sensor: Sensor,
    readings: Iterable[Reading],
    stuck_minutes: int = STUCK_MINUTES,
    now: Optional[datetime] = None,
) -> Optional[Alert]:
    """Return a 'sensor_stuck' Alert if a sensor holds identical values for at least `stuck_minutes`."""
    ordered = sorted(
        (r for r in readings if r.sensor_id == sensor.sensor_id),
        key=lambda r: _utc(r.ts),
    )
    if not ordered:
        return None

    streak_start = _utc(ordered[0].ts)
    streak_val = ordered[0].value
    for reading in ordered[1:]:
        if reading.value != streak_val:
            streak_start = _utc(reading.ts)
            streak_val = reading.value

    ref_ts = _utc(now) if now is not None else _utc(ordered[-1].ts)
    if ref_ts - streak_start >= timedelta(minutes=stuck_minutes):
        return Alert(
            alert_id=str(uuid.uuid4()),
            asset_id=sensor.asset_id,
            alert_type="sensor_stuck",
            indicator=sensor.indicator,
            raised_at=ref_ts,
            status="new",
        )
    return None