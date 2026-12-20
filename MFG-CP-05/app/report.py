"""Fourteen-day failure detection and weekly alert counts (F-07/R-08)."""
from datetime import timedelta
from collections import defaultdict
from .models import FailureRecord, Alert


def detection_summary():
    failures = FailureRecord.query.order_by(FailureRecord.failed_at).all()
    detected_count = 0
    details = []
    for failure in failures:
        match = Alert.query.filter(
            Alert.asset_id == failure.asset_id,
            Alert.raised_at >= failure.failed_at - timedelta(days=14),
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
    weekly = defaultdict(int)
    for alert in Alert.query.order_by(Alert.raised_at).all():
        weekly[(alert.asset_id, alert.raised_at.strftime("%G-W%V"))] += 1
    weekly_rows = [
        {"asset_id": asset_id, "week": week, "count": count}
        for (asset_id, week), count in sorted(weekly.items())
    ]
    return {
        "detected": detected_count,
        "detected_failures": detected_count,
        "failures": len(failures),
        "total_failures": len(failures),
        "failure_details": details,
        "alerts_per_asset_per_week": weekly_rows,
    }
