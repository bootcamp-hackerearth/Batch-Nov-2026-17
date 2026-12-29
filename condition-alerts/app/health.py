from datetime import datetime

from sqlalchemy import select, func

from .models import db, Sensor, SensorReading, Asset, Alert
from .logic import sensor_status


def sensors_health(
    as_of: datetime, silent_minutes: int = 30
) -> list[dict[str, str | datetime | None]]:
    """Include sensors with no readings; health measures arrival, not validity."""
    last = func.max(SensorReading.reading_time)
    stmt = (
        select(Sensor.sensor_id, Sensor.asset_id, last)
        .outerjoin(
            SensorReading,
            (Sensor.sensor_id == SensorReading.sensor_id)
            & (SensorReading.reading_time <= as_of),
        )
        .group_by(Sensor.sensor_id, Sensor.asset_id)
        .order_by(Sensor.sensor_id)
    )
    return [
        {
            "sensor_id": sid,
            "asset_id": aid,
            "last_reading_time": t,
            "status": sensor_status(t, as_of, silent_minutes),
        }
        for sid, aid, t in db.session.execute(stmt)
    ]


def assets_health(as_of: datetime, silent_minutes: int = 30) -> list[dict[str, str]]:
    """A silent sensor takes priority over an open-alert watch state."""
    silent = {
        s["asset_id"]
        for s in sensors_health(as_of, silent_minutes)
        if s["status"] == "silent"
    }
    watch = set(
        db.session.scalars(select(Alert.asset_id).where(Alert.status == "open"))
    )
    return [
        {
            "asset_id": a.asset_id,
            "name": a.name,
            "health": (
                "silent"
                if a.asset_id in silent
                else "watch" if a.asset_id in watch else "ok"
            ),
        }
        for a in db.session.scalars(select(Asset).order_by(Asset.asset_id))
    ]
