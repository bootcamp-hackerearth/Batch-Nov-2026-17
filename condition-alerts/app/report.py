from datetime import timedelta

from sqlalchemy import select, func, text

from .models import db, Asset, Alert, FailureRecord, SensorReading


def detection_summary(days: int = 14) -> dict[str, int | float]:
    """Count distinct detected failures and normalize alerts by asset-weeks."""

    sqlite = db.engine.dialect.name == "sqlite"
    if sqlite:
        lower = func.datetime(FailureRecord.failed_at, f"-{days} days")
    else:
        lower = func.timestampadd(text("DAY"), -days, FailureRecord.failed_at)
    raised = func.datetime(Alert.raised_at) if sqlite else Alert.raised_at
    failed = (
        func.datetime(FailureRecord.failed_at) if sqlite else FailureRecord.failed_at
    )

    exists = (
        select(Alert.alert_id)
        .where(
            Alert.asset_id == FailureRecord.asset_id, raised >= lower, raised < failed
        )
        .correlate(FailureRecord)
        .exists()
    )
    failures = db.session.scalar(select(func.count()).select_from(FailureRecord))
    detected = db.session.scalar(
        select(func.count()).select_from(FailureRecord).where(exists)
    )
    count = db.session.scalar(select(func.count()).select_from(Alert))
    assets = db.session.scalar(select(func.count()).select_from(Asset))
    first, last = db.session.execute(
        select(
            func.min(SensorReading.reading_time), func.max(SensorReading.reading_time)
        )
    ).one()
    weeks = (
        (last - first + timedelta(minutes=10)).total_seconds() / 604800
        if first is not None
        else 0
    )
    return {
        "failures": failures,
        "detected": detected,
        "alerts_per_asset_per_week": (
            round(count / (assets * weeks), 6) if assets and weeks else 0.0
        ),
    }
