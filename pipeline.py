"""Glue code: runs every rule for one asset (R-01 to R-08)."""
import config
from budget.false_alarms import create_review_task, current_threshold
from detection.anomaly import attach_scores
from detection.health import check_sensor_health
from detection.rules import detect_alerts
from features.sliding import build_windows


def run_pipeline(asset, sensors, store, now, past_alerts=None, scorer=None):
    """Return features, new alerts, the anomaly threshold in force, review task."""
    past_alerts = past_alerts or []

    features = build_windows(asset.asset_id, sensors, store)       # R-08 inside store.get
    if scorer is not None:
        attach_scores(features, scorer)
    else:
        attach_scores(features)

    threshold = current_threshold(past_alerts, asset.asset_id, now, config.ANOMALY_SCORE)

    alerts = detect_alerts(asset, features, threshold)             # R-01, R-02, R-03 (+R-05)
    alerts += check_sensor_health(sensors, store, now)             # R-04

    return {
        "features": features,
        "alerts": alerts,
        "anomaly_threshold": threshold,
        "review_task": create_review_task(past_alerts, asset.asset_id, now),
    }
