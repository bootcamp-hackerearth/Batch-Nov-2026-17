"""F-04/R-03: per-asset Isolation Forest anomaly scoring.

Training data must contain at least 14 days of healthy windows. A healthy
training window is one with no labelled failure in the following 14 days.
"""
from datetime import datetime, timedelta
from uuid import uuid4
from sklearn.ensemble import IsolationForest
from ..config import ANOMALY_SCORE

FEATURE_KEYS = ("vibration_rms", "vibration_peak", "vibration_kurtosis",
                "temperature_mean", "temperature_slope", "current_mean")

def train_asset_model(windows: list[dict], failures: list[dict], asset_id: str,
                      contamination: float = "auto"):
    selected = [w for w in windows if w["asset_id"] == asset_id]
    healthy = []
    for window in selected:
        end = datetime.fromisoformat(window["window_end"].replace("Z","+00:00"))
        has_near_failure = False
        for failure in failures:
            if failure["asset_id"] != asset_id: continue
            failed_at = datetime.fromisoformat(failure["failed_at"].replace("Z","+00:00"))
            if timedelta(0) <= failed_at-end <= timedelta(days=14):
                has_near_failure = True
                break
        if not has_near_failure:
            healthy.append(window)
    if len(healthy) < 2:
        raise ValueError("At least two healthy feature windows are required to fit the model.")
    healthy_times = [datetime.fromisoformat(w["window_end"].replace("Z","+00:00")) for w in healthy]
    if max(healthy_times) - min(healthy_times) < timedelta(days=14):
        raise ValueError("Isolation Forest training requires at least 14 days of healthy feature windows.")
    model = IsolationForest(n_estimators=100, contamination=contamination, random_state=42)
    model.fit([[float(w.get(k,0)) for k in FEATURE_KEYS] for w in healthy])
    return model

def score_window(model, window: dict) -> float:
    """Return a normalized anomaly score between 0 and 1 (higher is stranger)."""
    raw = float(model.decision_function([[float(window.get(k,0)) for k in FEATURE_KEYS]])[0])
    # Map decision_function to a bounded score. This is a practical score scale;
    # the production threshold must be calibrated on a labelled validation set.
    return max(0.0, min(1.0, 0.5 - raw))

def anomaly_alerts(asset_id: str, windows: list[dict], threshold: float = ANOMALY_SCORE) -> list[dict]:
    ordered = sorted([w for w in windows if w["asset_id"] == asset_id],
                     key=lambda w:w["window_end"])
    alerts = []
    for i in range(2, len(ordered)):
        group = ordered[i-2:i+1]
        if all(float(w.get("anomaly_score",0)) >= threshold for w in group):
            alerts.append({"alert_id":str(uuid4()), "asset_id":asset_id,
                           "type":"anomaly", "indicator":"combined",
                           "raised_at":group[-1]["window_end"], "status":"new"})
    return alerts
