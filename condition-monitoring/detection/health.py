"""F-06 Sensor health: silent sensor detection after 30 minutes without readings."""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Iterable, Optional

from config import SILENT_MINUTES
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