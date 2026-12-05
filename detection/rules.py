"""Enforce R-01 (vibration limit), R-02 (temperature limit), R-03 (anomaly alert)."""
from detection.anomaly import anomaly_alerts
from detection.thresholds import temperature_alerts, vibration_alerts


def detect_alerts(asset, features, anomaly_threshold=None):
    """All feature-based alerts for one asset."""
    alerts = []
    alerts += vibration_alerts(asset, features)                       # R-01
    alerts += temperature_alerts(asset, features)                     # R-02
    alerts += anomaly_alerts(asset, features, anomaly_threshold)      # R-03
    return alerts
