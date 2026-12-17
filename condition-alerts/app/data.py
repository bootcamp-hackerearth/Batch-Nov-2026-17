from sqlalchemy import select
from .models import db, Sensor, SensorReading
from .logic import valid

def query_rows(asset_id, indicator, end, start=None):
    stmt = (select(SensorReading.reading_time, SensorReading.value)
            .join(Sensor)
            .where(Sensor.asset_id == asset_id, Sensor.indicator == indicator,
                   SensorReading.reading_time <= end)
            .order_by(SensorReading.reading_time, SensorReading.sensor_id))
    if start is not None:
        stmt = stmt.where(SensorReading.reading_time >= start)
    return db.session.execute(stmt).all()

def read_rows(asset_id, indicator, start, end):
    rows = query_rows(asset_id, indicator, end, start)
    clean = [(stamp, value) for stamp, value in rows if valid(indicator, value)]
    return clean, len(rows) - len(clean)

def rule_input(asset_id, indicator, start, end, history_end=None):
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
