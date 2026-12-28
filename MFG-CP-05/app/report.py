"""Fourteen-day failure detection and weekly alert counts (F-07/R-08)."""
from datetime import timedelta
from collections import defaultdict
from .models import Asset, FailureRecord, Alert, SensorReading
from .extensions import db
from sqlalchemy import func
from .config import setting

def data_period_weeks():
    """Weeks covered by the stored readings (first to last reading date, inclusive)."""
    first, last = db.session.query(
        func.min(SensorReading.reading_time), func.max(SensorReading.reading_time)
    ).one()
    if first is None or last is None:
        return 0.0
    days = (last.date() - first.date()).days + 1
    return days / 7.0

def detection_summary():
    failures = FailureRecord.query.order_by(FailureRecord.failed_at).all()
    detected_count = 0
    details = []
    for failure in failures:
        match = Alert.query.filter(
            Alert.asset_id == failure.asset_id,
            Alert.raised_at >= failure.failed_at - timedelta(days=setting("DETECTION_WINDOW_DAYS")),
            Alert.raised_at <= failure.failed_at,
        ).first()
        detected = match is not None
        detected_count += int(detected)
        details.append({
            "failure_id": failure.failure_id,
            "asset_id": failure.asset_id,
            "failed_at": failure.failed_at.isoformat(sep=" "),
            "detected": detected,
            "alert_id": match.alert_id if match else None,
        })
    alerts = Alert.query.order_by(Alert.raised_at).all()
    weekly = defaultdict(int)
    for alert in alerts:
        weekly[(alert.asset_id, alert.raised_at.strftime("%G-W%V"))] += 1
    weekly_breakdown = [
        {"asset_id": asset_id, "week": week, "count": count}
        for (asset_id, week), count in sorted(weekly.items())
    ]

    asset_count = Asset.query.count()
    weeks = data_period_weeks()
    alerts_per_asset_per_week = (
        round(len(alerts) / (asset_count * weeks), 3) if asset_count and weeks else 0.0
    )

    return {
        "detected": detected_count,
        "detected_failures": detected_count,
        "failures": len(failures),
        "total_failures": len(failures),
        "failure_details": details,
        "alerts_per_asset_per_week": alerts_per_asset_per_week,
        "weekly_breakdown": weekly_breakdown,
    }