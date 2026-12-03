"""Evaluation metrics for labelled alert/failure records."""
from typing import Iterable
from models.entities import Alert, FailureEvent

def calculate_metrics(alerts: Iterable[Alert], failures: Iterable[FailureEvent]) -> dict[str, float | int]:
    alert_list = list(alerts)
    failure_list = list(failures)
    true_alerts = sum(1 for a in alert_list if a.status == "confirmed")
    false_alerts = sum(1 for a in alert_list if a.status == "false_alarm")
    detected_failures = min(true_alerts, len(failure_list))
    precision = true_alerts / (true_alerts + false_alerts) if true_alerts + false_alerts else 0.0
    recall = detected_failures / len(failure_list) if failure_list else 0.0
    false_alarm_rate = false_alerts / len(alert_list) if alert_list else 0.0
    return {
        "true_alerts": true_alerts, "false_alerts": false_alerts,
        "detected_failures": detected_failures, "total_failures": len(failure_list),
        "precision": round(precision * 100, 2),
        "recall": round(recall * 100, 2),
        "false_alarm_rate": round(false_alarm_rate * 100, 2),
    }

def render_report(metrics: dict[str, float | int]) -> str:
    return (
        "PREDICTIVE MAINTENANCE EVALUATION\\n"
        f"True alerts: {metrics['true_alerts']}\\n"
        f"False alerts: {metrics['false_alerts']}\\n"
        f"Failures: {metrics['detected_failures']}/{metrics['total_failures']}\\n"
        f"Precision: {metrics['precision']}%\\n"
        f"Recall: {metrics['recall']}%\\n"
        f"False alarm rate: {metrics['false_alarm_rate']}%"
    )
