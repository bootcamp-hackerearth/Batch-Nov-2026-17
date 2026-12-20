"""Threshold and trend rules (F-02, F-03, R-02, R-03, R-05)."""
import logging
from collections import defaultdict
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from .config import Settings
from .data import read_readings
from .models import Alert, Asset, Sensor, Threshold

STEP = timedelta(minutes=10)
log = logging.getLogger(__name__)


def threshold_events(rows, limit, consecutive=Settings.consecutive_readings):
    """One event per breach in a single sensor stream, at the Nth reading with no gap."""
    run, previous = [], None
    for time, value in rows:
        if previous and time - previous != STEP:
            run = []
        run = run + [time] if value > limit else []
        previous = time
        if len(run) == consecutive:
            yield "threshold", run[0], time


def trend_events(rows, trend_factor=Settings.trend_factor):
    """One event per breach of the trend factor within a single sensor stream."""
    active = False
    for i in range(149, len(rows)):
        day = sum(v for _, v in rows[i - 149:i - 5]) / 144
        hour = sum(v for _, v in rows[i - 5:i + 1]) / 6
        breach = day > 0 and hour > trend_factor * day
        if breach and not active:
            yield "trend", rows[i - 5][0], rows[i][0]
        active = breach


def _has_open_alert(db, asset_id, indicator):
    return db.scalar(select(Alert.alert_id).where(
        Alert.asset_id == asset_id, Alert.indicator == indicator, Alert.status == "open")) is not None


def run_rules(db, start=None, end=None, settings=None):
    settings = settings or Settings()
    began = datetime.now(timezone.utc)
    limits = {(t.indicator, t.asset_class): float(t.limit_value) for t in db.scalars(select(Threshold))}
    created = read = invalid_count = skipped = 0
    pairs = defaultdict(list)
    for asset_id, indicator, sensor_id in db.execute(
            select(Sensor.asset_id, Sensor.indicator, Sensor.sensor_id)
            .order_by(Sensor.asset_id, Sensor.indicator, Sensor.sensor_id)):
        pairs[asset_id, indicator].append(sensor_id)

    for (asset_id, indicator), sensor_ids in pairs.items():
        streams = []
        for sensor_id in sensor_ids:
            # Load earlier readings for trend history, but never mix sensor streams.
            rows, invalid = read_readings(db, asset_id, indicator, end=end, sensor_id=sensor_id)
            bad = [t for t in invalid if not start or t >= start]
            read += sum(1 for t, _ in rows if not start or t >= start) + len(bad)
            invalid_count += len(bad)
            if rows:
                streams.append(rows)

        if _has_open_alert(db, asset_id, indicator):
            continue
        handled = db.scalar(select(func.max(Alert.raised_at)).where(
            Alert.asset_id == asset_id, Alert.indicator == indicator))
        asset_class = db.get(Asset, asset_id).asset_class
        limit = limits.get((indicator, asset_class), limits.get((indicator, "all")))

        def new(found):
            return [e for e in found
                    if (not start or e[2] >= start) and (not handled or e[2] > handled)]

        # The threshold rule runs first (TDD section 15); trend applies if it finds nothing.
        events = []
        if limit is not None:
            for rows in streams:
                events.extend(new(threshold_events(rows, limit, settings.consecutive_readings)))
        if not events:
            for rows in streams:
                events.extend(new(trend_events(rows, settings.trend_factor)))
        if not events:
            continue
        # Keep the earliest qualifying event across sensors of this asset/indicator.
        kind, first, trigger = min(events, key=lambda e: (e[2], e[1]))
        # raised_at is the time of the reading that triggered the alert.
        db.add(Alert(asset_id=asset_id, indicator=indicator, alert_type=kind,
                     first_reading_time=first, last_reading_time=trigger,
                     raised_at=trigger, status="open"))
        # Commit per pair, so one conflict cannot discard the alerts of the other pairs.
        try:
            db.commit()
            created += 1
        except IntegrityError:
            db.rollback()
            if not _has_open_alert(db, asset_id, indicator):
                raise  # not the open_key conflict from an overlapping run: a real error
            skipped += 1
            log.info("open alert for %s/%s was created by another run; skipped", asset_id, indicator)
    log.info("rule run start=%s end=%s readings_read=%d invalid=%d alerts_created=%d skipped=%d",
             began.isoformat(" ", "seconds"), datetime.now(timezone.utc).isoformat(" ", "seconds"),
             read, invalid_count, created, skipped)
    return {"alerts_created": created, "invalid_readings": invalid_count}
