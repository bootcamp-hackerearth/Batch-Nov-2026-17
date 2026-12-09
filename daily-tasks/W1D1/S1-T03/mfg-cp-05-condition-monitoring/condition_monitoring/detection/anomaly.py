"""F-04/R-03: per-asset Isolation Forest training and anomaly alerting."""
from datetime import datetime, timedelta, timezone
from uuid import uuid4
from sklearn.ensemble import IsolationForest
from ..config import ANOMALY_SCORE

FEATURE_KEYS = (
    "vibration_rms", "vibration_peak", "vibration_kurtosis",
    "temperature_mean", "temperature_slope", "current_mean",
)


def _parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def train_asset_model(windows: list[dict], failures: list[dict], asset_id: str,
                      contamination: str | float = "auto") -> IsolationForest:
    """Fit one model from >=14 days of windows with no failure in the next 14 days."""
    selected = [window for window in windows if window.get("asset_id") == asset_id]
    healthy = []
    for window in selected:
        end = _parse_time(window["window_end"])
        near_failure = any(
            failure.get("asset_id") == asset_id
            and timedelta(0) <= _parse_time(failure["failed_at"]) - end <= timedelta(days=14)
            for failure in failures
        )
        if not near_failure:
            healthy.append(window)

    if len(healthy) < 2:
        raise ValueError("At least two healthy feature windows are required to fit the model.")
    healthy_times = [_parse_time(window["window_end"]) for window in healthy]
    if max(healthy_times) - min(healthy_times) < timedelta(days=14):
        raise ValueError("Isolation Forest training requires at least 14 days of healthy feature windows.")

    model = IsolationForest(n_estimators=100, contamination=contamination, random_state=42)
    model.fit([[float(window.get(key, 0.0)) for key in FEATURE_KEYS]
               for window in healthy])
    return model


def score_window(model: IsolationForest, window: dict) -> float:
    """Convert Isolation Forest decision values to a bounded 0..1 anomaly score."""
    raw = float(model.decision_function(
        [[float(window.get(key, 0.0)) for key in FEATURE_KEYS]]
    )[0])
    return max(0.0, min(1.0, 0.5 - raw))


def anomaly_alerts(asset_id: str, windows: list[dict],
                   threshold: float = ANOMALY_SCORE) -> list[dict]:
    ordered = sorted(
        [window for window in windows if window.get("asset_id") == asset_id],
        key=lambda window: window["window_end"],
    )
    alerts = []
    for index in range(2, len(ordered)):
        last_three = ordered[index - 2:index + 1]
        previous_was_above = (
            index >= 3
            and float(ordered[index - 3].get("anomaly_score", 0.0)) >= threshold
        )
        if (not previous_was_above
                and all(float(window.get("anomaly_score", 0.0)) >= threshold
                        for window in last_three)):
            alerts.append({
                "alert_id": str(uuid4()), "asset_id": asset_id,
                "type": "anomaly", "indicator": "combined",
                "raised_at": last_three[-1]["window_end"], "status": "new",
            })
    return alerts
