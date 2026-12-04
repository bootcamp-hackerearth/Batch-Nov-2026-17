from models.entities import Alert, FailureEvent
from evaluation.report import calculate_metrics
from datetime import datetime

def test_precision_recall_and_false_alarm_rate():
    alerts = [
        Alert("A1", "M1", "vibration_rms", "Alert", status="confirmed"),
        Alert("A2", "M1", "vibration_rms", "Alert", status="false_alarm"),
    ]
    failures = [FailureEvent("F1", "M1", datetime.now(), "Bearing issue")]
    result = calculate_metrics(alerts, failures)
    assert result["precision"] == 50.0
    assert result["recall"] == 100.0
    assert result["false_alarm_rate"] == 50.0
