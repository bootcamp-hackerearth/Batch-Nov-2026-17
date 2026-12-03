"""Simple anomaly-score rule interface; no trained ML model is claimed."""
from models.entities import Alert

def anomaly_alert(asset_id: str, score: float, threshold: float, alert_id: str) -> Alert | None:
    if score >= threshold:
        return Alert(alert_id, asset_id, "anomaly_score",
                     f"Anomaly score {score:.2f} reached threshold {threshold:.2f}")
    return None
