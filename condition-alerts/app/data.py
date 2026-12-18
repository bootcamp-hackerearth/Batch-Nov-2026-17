from datetime import datetime

from sqlalchemy import select
from sqlalchemy.engine import Row

from .models import db, Sensor, SensorReading
from .logic import Reading, valid


def query_rows(
    asset_id: str, indicator: str, end: datetime, start: datetime | None = None
) -> list[Row]:
    """Retrieve stored readings in timestamp order using the sensor relationship."""
    stmt = (
        select(SensorReading.reading_time, SensorReading.value)
        .join(SensorReading.sensor)
        .where(
            Sensor.asset_id == asset_id,
            Sensor.indicator == indicator,
            SensorReading.reading_time <= end,
        )
        .order_by(SensorReading.reading_time, SensorReading.sensor_id)
    )
    if start is not None:
        stmt = stmt.where(SensorReading.reading_time >= start)
    return list(db.session.execute(stmt).all())


def read_rows(
    asset_id: str, indicator: str, start: datetime, end: datetime
) -> tuple[list[Reading], int]:
    """Return valid readings and the count excluded from the requested range."""
    rows = query_rows(asset_id, indicator, end, start)
    clean = [(stamp, value) for stamp, value in rows if valid(indicator, value)]
    return clean, len(rows) - len(clean)


def rule_input(
    asset_id: str,
    indicator: str,
    start: datetime,
    end: datetime,
    history_end: datetime | None = None,
) -> tuple[list[Reading], int, int]:
    """Load history for duplicate detection; count only the requested range."""
    history = []
    total = invalid = 0
    for stamp, value in query_rows(asset_id, indicator, history_end or end):
        accepted = valid(indicator, value)
        if start <= stamp <= end:
            total += 1
            invalid += not accepted
        if accepted:
            history.append((stamp, value))
    return history, total, invalid
