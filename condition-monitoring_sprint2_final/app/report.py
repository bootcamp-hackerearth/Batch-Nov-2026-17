"""Detection summary (F-07, R-08): how many recorded failures had an alert shortly before."""
from datetime import timedelta

from flask import current_app
from sqlalchemy import func

from app.extensions import db
from app.models import Alert, Asset, FailureRecord, SensorReading


def detection_summary():
    window = timedelta(days=current_app.config["DETECTION_WINDOW_DAYS"])

    failures = FailureRecord.query.all()
    detected = 0
    for failure in failures:
        found = (Alert.query.filter(Alert.asset_id == failure.asset_id,
                                    Alert.raised_at >= failure.failed_at - window,
                                    Alert.raised_at <= failure.failed_at).first())
        if found:
            detected += 1

    # weeks in the data period = number of calendar days with data / 7
    first, last = db.session.query(func.min(SensorReading.reading_time),
                                   func.max(SensorReading.reading_time)).one()
    weeks = ((last.date() - first.date()).days + 1) / 7 if first else 0
    assets = Asset.query.count()
    per_week = Alert.query.count() / (assets * weeks) if assets and weeks else 0

    return {"failures": len(failures), "detected": detected,
            "alerts_per_asset_per_week": round(per_week, 2)}
