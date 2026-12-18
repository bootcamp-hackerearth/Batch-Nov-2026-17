from collections import defaultdict
from datetime import datetime, timezone
from time import perf_counter

from flask import current_app
from sqlalchemy import select

from .data import rule_input
from .logic import choose_event
from .models import Alert, Asset, Sensor, Threshold, db


def _alert_history(
    existing: list[Alert],
) -> tuple[set[tuple[str, str]], dict[tuple[str, str], list[datetime]]]:
    """Index open alerts and prior event times by asset and indicator."""
    opened = {(a.asset_id, a.indicator) for a in existing if a.status == "open"}
    grouped = defaultdict(list)
    for alert in existing:
        grouped[(alert.asset_id, alert.indicator)].append(alert.raised_at)
    return opened, grouped


def run_rules(start: datetime, end: datetime) -> dict[str, int]:
    """Scan readings and save new alerts as one transaction."""
    began = datetime.now(timezone.utc)
    timer = perf_counter()
    settings = current_app.config["RULE_SETTINGS"]
    created = invalid = total = 0
    current_app.logger.info("rule_run start=%s from=%s to=%s", began, start, end)
    try:

        assets = db.session.scalars(
            select(Asset).order_by(Asset.asset_id).with_for_update()
        ).all()
        limits = {
            (t.indicator, t.asset_class): t.limit_value
            for t in db.session.scalars(select(Threshold))
        }
        existing = db.session.scalars(select(Alert).with_for_update()).all()
        opened, grouped = _alert_history(list(existing))
        sensor_pairs = db.session.execute(
            select(Sensor.asset_id, Sensor.indicator).distinct()
        ).all()
        indicators = {}
        for asset_id, indicator in sensor_pairs:
            indicators.setdefault(asset_id, []).append(indicator)
        for asset in assets:
            for indicator in sorted(indicators.get(asset.asset_id, [])):
                key = (asset.asset_id, indicator)
                reviewed = grouped.get(key, ())
                history_end = max([end, *reviewed])
                rows, count, bad = rule_input(
                    asset.asset_id, indicator, start, end, history_end
                )
                invalid += bad
                total += count
                if key in opened:
                    continue
                limit = limits.get(
                    (indicator, asset.asset_class), limits.get((indicator, "all"))
                )
                event = choose_event(
                    rows,
                    start,
                    end,
                    limit,
                    reviewed,
                    settings.consecutive_readings,
                    settings.trend_factor,
                )
                if event:
                    db.session.add(
                        Alert(
                            asset=asset,
                            indicator=indicator,
                            alert_type=event.kind,
                            first_reading_time=event.first_reading_time,
                            raised_at=event.raised_at,
                            status="open",
                        )
                    )
                    opened.add(key)
                    created += 1
        db.session.commit()
    except Exception:
        db.session.rollback()
        current_app.logger.exception(
            "rule_run failed start=%s end=%s", began, datetime.now(timezone.utc)
        )
        raise
    current_app.logger.info(
        "rule_run end=%s readings=%d invalid=%d alerts=%d seconds=%.3f",
        datetime.now(timezone.utc),
        total,
        invalid,
        created,
        perf_counter() - timer,
    )
    return {"alerts_created": created, "invalid_readings": invalid}
