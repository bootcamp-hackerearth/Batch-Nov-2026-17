"""Detection summary (F-07, R-08)."""
from datetime import timedelta

from sqlalchemy import func, select

from .config import Settings
from .models import Alert, Asset, Failure, Reading


def detection_summary(db, settings=None):
    window = timedelta(days=(settings or Settings()).detection_window_days)
    failures = db.scalars(select(Failure)).all()
    detected = sum(1 for f in failures if db.scalar(select(Alert.alert_id).where(
        Alert.asset_id == f.asset_id, Alert.raised_at.between(f.failed_at - window, f.failed_at)).limit(1)))
    first, last = db.execute(select(func.min(Reading.reading_time), func.max(Reading.reading_time))).one()
    weeks = (last - first).total_seconds() / 604800 if first else 0
    assets = db.scalar(select(func.count()).select_from(Asset))
    alerts = db.scalar(select(func.count()).select_from(Alert))
    return {"failures": len(failures), "detected": detected,
            "alerts_per_asset_per_week": round(alerts / (assets * weeks), 3) if assets and weeks else 0}
