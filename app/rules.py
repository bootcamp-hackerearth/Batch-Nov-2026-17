"""Threshold and trend rules (F-02, F-03, R-02, R-03, R-05)."""
from datetime import timedelta

from flask import current_app

from app.data import limit_for, load_limits, load_readings
from app.extensions import db
from app.models import Alert, Asset, Sensor


def find_threshold_alert(readings, limit, needed, step):
    """R-02: `needed` readings in a row above the limit, one `step` apart, no gap.

    `readings` = [(time, value)] valid readings in time order.
    Returns (first_reading_time, raised_at) or None. raised_at is the time of the
    reading that completed the pattern."""
    run = []
    for reading_time, value in readings:
        if value <= limit:                                   # equal to the limit is not above it
            run = []
            continue
        if run and reading_time - run[-1][0] != step:        # a missing reading breaks the run
            run = []
        run.append((reading_time, value))
        if len(run) == needed:
            return run[0][0], run[-1][0]
    return None


def find_trend_alert(readings, first_allowed_time, factor, hour_count, day_count):
    """R-03: mean of the last `hour_count` readings > factor * mean of the `day_count` before them.

    Checked at every reading whose time is >= first_allowed_time (the readings
    before it are only history). Returns (first_reading_time, raised_at) or None."""
    total = hour_count + day_count
    for end in range(total, len(readings) + 1):              # readings[end - 1] is the newest
        if readings[end - 1][0] < first_allowed_time:
            continue
        hour = [value for _, value in readings[end - hour_count:end]]
        day = [value for _, value in readings[end - total:end - hour_count]]
        hour_mean, day_mean = sum(hour) / hour_count, sum(day) / day_count
        if day_mean > 0 and hour_mean > factor * day_mean:
            return readings[end - hour_count][0], readings[end - 1][0]
    return None


def run_rules(start, end):
    """Apply both rules to every sensor between start and end. Returns (alerts_created, invalid_readings).

    Order follows the TDD: the threshold rule runs first, then the trend rule.
    R-05: no alert is created while one is open for the same asset and indicator."""
    config = current_app.config
    step = timedelta(minutes=config["READING_STEP_MINUTES"])
    needed_for_trend = config["TREND_HOUR_READINGS"] + config["TREND_DAY_READINGS"]
    # history before `start` for the trend rule: enough readings plus a safety margin
    history_start = start - step * (needed_for_trend + 6)

    limits = load_limits()
    open_problems = {(a.asset_id, a.indicator) for a in Alert.query.filter_by(status="open")}
    sensors = (db.session.query(Sensor, Asset).join(Asset, Sensor.asset_id == Asset.asset_id)
               .order_by(Asset.asset_id, Sensor.indicator).all())

    loaded, invalid_total = [], 0
    for sensor, asset in sensors:
        valid, invalid = load_readings(sensor.sensor_id, sensor.indicator, history_start, end)
        invalid_total += sum(1 for t in invalid if t >= start)
        loaded.append((sensor, asset, valid))

    created = 0

    def raise_alert(asset, sensor, alert_type, found):
        nonlocal created
        first_time, raised_at = found
        db.session.add(Alert(asset_id=asset.asset_id, indicator=sensor.indicator, alert_type=alert_type,
                             first_reading_time=first_time, raised_at=raised_at, status="open"))
        open_problems.add((asset.asset_id, sensor.indicator))
        created += 1

    # 1) threshold rule
    for sensor, asset, valid in loaded:
        if (asset.asset_id, sensor.indicator) in open_problems:
            continue
        limit = limit_for(limits, sensor.indicator, asset.asset_class)
        if limit is None:
            continue
        found = find_threshold_alert([r for r in valid if r[0] >= start], limit,
                                     config["CONSECUTIVE_READINGS"], step)
        if found:
            raise_alert(asset, sensor, "threshold", found)

    # 2) trend rule (only where no alert is open now)
    for sensor, asset, valid in loaded:
        if (asset.asset_id, sensor.indicator) in open_problems:
            continue
        found = find_trend_alert(valid, start, config["TREND_FACTOR"],
                                 config["TREND_HOUR_READINGS"], config["TREND_DAY_READINGS"])
        if found:
            raise_alert(asset, sensor, "trend", found)

    db.session.commit()
    return created, invalid_total
