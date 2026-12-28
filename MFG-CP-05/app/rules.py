"""Explainable threshold and trend rules from revised BRD F-01 to F-03."""
import logging
from datetime import timedelta

from .config import setting
from .data import read_sensor_readings as valid_readings
from .extensions import db, utcnow
from .models import Asset, Sensor, Threshold, Alert

logger = logging.getLogger(__name__)

def threshold_for(asset, indicator):
    row = db.session.get(Threshold, (indicator, asset.asset_class))
    if row is None:
        row = db.session.get(Threshold, (indicator, "all"))
    return float(row.limit_value) if row else None


def has_open_alert(asset_id, indicator):
    return Alert.query.filter_by(asset_id=asset_id, indicator=indicator, status="open").first() is not None


def alert_exists_for_episode(asset_id, indicator, kind, first_time):
    return Alert.query.filter_by(
        asset_id=asset_id, indicator=indicator,
        alert_type=kind, first_reading_time=first_time,
    ).first() is not None


def add_alert(asset_id, indicator, kind, first_time, raised_at):
    if has_open_alert(asset_id, indicator):
        return None
    if alert_exists_for_episode(asset_id, indicator, kind, first_time):
        return None
    alert = Alert(
        asset_id=asset_id, indicator=indicator, alert_type=kind,
        first_reading_time=first_time, raised_at=raised_at, status="open"
    )
    db.session.add(alert)
    db.session.flush()
    return alert

def run_rules(start=None, end=None):
    """Run both rules against stored readings, optionally restricted to [start, end]."""
    created_ids = []
    started_at = utcnow()
    readings_read = 0
    invalid_total = 0
    try:
        sensors = Sensor.query.order_by(Sensor.sensor_id).all()
        needed = setting("CONSECUTIVE_READINGS")
        trend_factor = setting("TREND_FACTOR")
        for sensor in sensors:
            asset = db.session.get(Asset, sensor.asset_id)
            # Count invalid rows only in the requested interval. Trend analysis
            # needs a 24-hour look-back before `from` so a selected event window
            # still has its preceding baseline available.
            if start is None:
                rows, invalid = valid_readings(sensor.sensor_id, None, end)
                window_valid = len(rows)
            else:
                window_rows, invalid = valid_readings(sensor.sensor_id, start, end)
                window_valid = len(window_rows)
                rows, _ = valid_readings(sensor.sensor_id, start - timedelta(days=1), end)
            invalid_total += invalid
            readings_read += window_valid + invalid
            if not rows:
                continue

            # R-02: exactly three consecutive readings, ten minutes apart.
            limit = threshold_for(asset, sensor.indicator)
            if limit is not None and not has_open_alert(asset.asset_id, sensor.indicator):
                run = []
                for reading in rows:
                    if float(reading.value) > limit:
                        if run and reading.reading_time - run[-1].reading_time != timedelta(minutes=10):
                            run = []
                        run.append(reading)
                    else:
                        run = []
                    if len(run) == needed:
                        three = run[-needed:]
                        if start is not None and three[-1].reading_time < start:
                            continue
                        alert = add_alert(
                            asset.asset_id, sensor.indicator, "threshold",
                            three[0].reading_time, three[-1].reading_time
                        )
                        if alert:
                            created_ids.append(alert.alert_id)
                            break          # an open alert now exists, so stop
                        # otherwise: duplicate of a reviewed episode, keep scanning

            # R-03: evaluate each rolling hour against its preceding 24 hours.
            # This finds planted deterioration events even when later readings
            # have returned to normal by the time the monthly rule run executes.
            if len(rows) >= 150 and not has_open_alert(asset.asset_id, sensor.indicator):
                was_triggered = False
                for end_index in range(150, len(rows) + 1):
                    recent = rows[end_index - 6:end_index]
                    previous = rows[end_index - 150:end_index - 6]
                    hour_mean = sum(float(item.value) for item in recent) / 6
                    day_mean = sum(float(item.value) for item in previous) / 144
                    triggered = day_mean > 0 and hour_mean > trend_factor * day_mean
                    if triggered and not was_triggered:
                        if not (start is not None and recent[-1].reading_time < start):
                            alert = add_alert(
                                asset.asset_id, sensor.indicator, "trend",
                                recent[0].reading_time, recent[-1].reading_time
                            )
                            if alert:
                                created_ids.append(alert.alert_id)
                                break
                    was_triggered = triggered
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    logger.info(
    "Rule run: start=%s end=%s readings_read=%d invalid=%d alerts_created=%d",
    started_at.isoformat(sep=" "), utcnow().isoformat(sep=" "),
    readings_read, invalid_total, len(created_ids),
    )
    # Keep both keys for clients that consumed the earlier development build.
    return {
        "alerts_created": len(created_ids),
        "created_alerts": len(created_ids),
        "alert_ids": created_ids,
        "invalid_readings": invalid_total,
    }
