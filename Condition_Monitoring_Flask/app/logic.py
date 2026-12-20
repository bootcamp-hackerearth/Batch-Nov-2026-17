from datetime import datetime, timedelta
from decimal import Decimal
from sqlalchemy import and_
from .extensions import db
from .models import Asset, Sensor, SensorReading, Threshold, FailureRecord, Alert, WorkOrder

PHYSICAL_RANGES = {
    'vibration_rms': (0, 100),
    'temperature': (-20, 150),
    'current': (0, 500),
}
PRIORITY_DUE_HOURS = {'A': ('P1', 24), 'B': ('P2', 72), 'C': ('P3', 168)}

class ValidationError(ValueError):
    pass

class NotFoundError(LookupError):
    pass

class ConflictError(RuntimeError):
    pass

def parse_datetime(value):
    if isinstance(value, datetime):
        return value
    if not isinstance(value, str) or not value.strip():
        raise ValidationError('Date/time must be a non-empty ISO datetime string.')
    try:
        return datetime.fromisoformat(value.strip().replace('Z', '+00:00')).replace(tzinfo=None)
    except ValueError as exc:
        raise ValidationError('Invalid datetime. Use YYYY-MM-DDTHH:MM:SS.') from exc

def valid_reading(indicator, value):
    if value is None or indicator not in PHYSICAL_RANGES:
        return False
    low, high = PHYSICAL_RANGES[indicator]
    try:
        return low <= float(value) <= high
    except (TypeError, ValueError):
        return False

def readings_for(asset_id, indicator, start=None, end=None):
    query = (db.session.query(SensorReading, Sensor)
             .join(Sensor, Sensor.sensor_id == SensorReading.sensor_id)
             .filter(Sensor.asset_id == asset_id, Sensor.indicator == indicator))
    if start:
        query = query.filter(SensorReading.reading_time >= start)
    if end:
        query = query.filter(SensorReading.reading_time <= end)
    rows = query.order_by(SensorReading.reading_time.asc()).all()
    valid, invalid = [], 0
    for reading, sensor in rows:
        if valid_reading(indicator, reading.value):
            valid.append(reading)
        else:
            invalid += 1
    return valid, invalid, len(rows)

def get_limit(indicator, asset_class):
    row = Threshold.query.filter_by(indicator=indicator, asset_class=asset_class).first()
    if row is None:
        row = Threshold.query.filter_by(indicator=indicator, asset_class='all').first()
    return float(row.limit_value) if row else None

def has_open_alert(asset_id, indicator):
    return Alert.query.filter_by(asset_id=asset_id, indicator=indicator, status='open').first() is not None

def run_rules(start, end, trend_factor=1.3, consecutive=3):
    start, end = parse_datetime(start), parse_datetime(end)
    if start > end:
        raise ValidationError("'from' must be earlier than or equal to 'to'.")
    created, invalid_total, read_total = [], 0, 0
    for sensor in Sensor.query.order_by(Sensor.asset_id, Sensor.indicator).all():
        asset = db.session.get(Asset, sensor.asset_id)
        limit = get_limit(sensor.indicator, asset.asset_class)
        valid, invalid, total = readings_for(asset.asset_id, sensor.indicator, start, end)
        invalid_total += invalid
        read_total += total
        # Current readings are validated and counted, but no current threshold is supplied.
        if limit is None:
            continue
        if not valid or has_open_alert(asset.asset_id, sensor.indicator):
            continue
        # Threshold: three consecutive values, exactly 10 minutes apart.
        run = []
        threshold_candidate = None
        for reading in valid:
            if float(reading.value) > limit:
                if run and reading.reading_time - run[-1].reading_time != timedelta(minutes=10):
                    run = []
                run.append(reading)
                if len(run) >= consecutive:
                    threshold_candidate = run[-consecutive:]
                    break
            else:
                run = []
        if threshold_candidate:
            alert = Alert(asset_id=asset.asset_id, indicator=sensor.indicator, alert_type='threshold',
                          first_reading_time=threshold_candidate[0].reading_time,
                          last_reading_time=threshold_candidate[-1].reading_time,
                          raised_at=threshold_candidate[-1].reading_time, status='open')
            db.session.add(alert); db.session.flush(); created.append(alert)
            continue
        # Trend: most recent 6 valid readings vs preceding 144 valid readings.
        if len(valid) >= 150:
            recent = valid[-6:]
            previous = valid[-150:-6]
            hour_mean = sum(float(x.value) for x in recent) / 6
            day_mean = sum(float(x.value) for x in previous) / 144
            if day_mean > 0 and hour_mean > trend_factor * day_mean:
                alert = Alert(asset_id=asset.asset_id, indicator=sensor.indicator, alert_type='trend',
                              first_reading_time=recent[0].reading_time,
                              last_reading_time=recent[-1].reading_time,
                              raised_at=recent[-1].reading_time, status='open')
                db.session.add(alert); db.session.flush(); created.append(alert)
    db.session.commit()
    return {'alerts_created': len(created), 'invalid_readings': invalid_total,
            'readings_read': read_total, 'alert_ids': [a.alert_id for a in created]}

def confirm_alert(alert_id, now=None):
    alert = db.session.get(Alert, alert_id)
    if not alert:
        raise NotFoundError('Alert not found.')
    if alert.status != 'open' or WorkOrder.query.filter_by(alert_id=alert_id).first():
        raise ConflictError('Only an open alert can be confirmed; a work order already exists or the alert is final.')
    asset = db.session.get(Asset, alert.asset_id)
    priority, hours = PRIORITY_DUE_HOURS[asset.criticality]
    created_at = now or datetime.utcnow()
    work_order = WorkOrder(alert_id=alert.alert_id, asset_id=asset.asset_id, priority=priority,
                           created_at=created_at, due_by=created_at + timedelta(hours=hours), status='open')
    db.session.add(work_order); db.session.flush()
    alert.status = 'confirmed'
    alert.work_order_id = work_order.work_order_id
    db.session.commit()
    return work_order

def reject_alert(alert_id, reason):
    alert = db.session.get(Alert, alert_id)
    if not alert:
        raise NotFoundError('Alert not found.')
    if alert.status != 'open':
        raise ConflictError('Only an open alert can be marked as a false alarm.')
    if not isinstance(reason, str) or not reason.strip():
        raise ValidationError('A false-alarm reason is required.')
    if len(reason.strip()) > 200:
        raise ValidationError('Reason must be 200 characters or fewer.')
    alert.status = 'false_alarm'; alert.false_alarm_reason = reason.strip()
    db.session.commit()
    return alert

def sensor_health(as_of):
    as_of = parse_datetime(as_of)
    results = []
    for sensor in Sensor.query.order_by(Sensor.sensor_id).all():
        latest = (SensorReading.query.filter(SensorReading.sensor_id == sensor.sensor_id,
                    SensorReading.reading_time <= as_of).order_by(SensorReading.reading_time.desc()).first())
        silent = latest is None or as_of - latest.reading_time > timedelta(minutes=30)
        results.append({'sensor_id': sensor.sensor_id, 'asset_id': sensor.asset_id,
                        'last_reading_time': latest.reading_time.isoformat(sep=' ') if latest else None,
                        'status': 'silent' if silent else 'ok'})
    return results

def asset_health(as_of):
    sensors = sensor_health(as_of)
    by_asset = {}
    for item in sensors:
        by_asset.setdefault(item['asset_id'], []).append(item)
    result = []
    for asset in Asset.query.order_by(Asset.asset_id).all():
        if any(s['status'] == 'silent' for s in by_asset.get(asset.asset_id, [])):
            status = 'silent'
        elif Alert.query.filter_by(asset_id=asset.asset_id, status='open').first():
            status = 'watch'
        else:
            status = 'ok'
        result.append({'asset_id': asset.asset_id, 'name': asset.name, 'health': status})
    return result

def detection_summary():
    failures = FailureRecord.query.all()
    detected = 0
    window = int(__import__('flask').current_app.config.get('DETECTION_WINDOW_DAYS', 14))
    for failure in failures:
        match = Alert.query.filter(Alert.asset_id == failure.asset_id,
            Alert.raised_at >= failure.failed_at - timedelta(days=window),
            Alert.raised_at <= failure.failed_at).first()
        if match:
            detected += 1
    if failures:
        min_time = db.session.query(db.func.min(SensorReading.reading_time)).scalar()
        max_time = db.session.query(db.func.max(SensorReading.reading_time)).scalar()
        weeks = max((max_time - min_time).total_seconds() / (7 * 86400), 1 / 7) if min_time and max_time else 1
    else:
        weeks = 1
    asset_count = max(Asset.query.count(), 1)
    alert_count = Alert.query.count()
    return {'failures': len(failures), 'detected': detected,
            'alerts_per_asset_per_week': round(alert_count / (asset_count * weeks), 4)}
