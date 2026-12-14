from evaluation.metrics import evaluate_alerts


def test_evaluation_precision_and_recall():
    alerts = [
        {"asset_id": "A1", "raised_at": "2026-01-01T10:00:00"},
        {"asset_id": "A2", "raised_at": "2026-01-01T10:00:00"},
    ]
    failures = [{"asset_id": "A1", "failed_at": "2026-01-03T10:00:00"}]
    result = evaluate_alerts(alerts, failures)
    assert result["precision"] == 0.5
    assert result["recall"] == 1.0


def test_evaluation_includes_lead_time_and_false_alarm_metrics():
    alerts = [
        {"type": "threshold", "asset_id": "A1", "raised_at": "2026-01-01T10:00:00", "status": "confirmed"},
        {"type": "threshold", "asset_id": "A2", "raised_at": "2026-01-01T10:00:00", "status": "false_alarm"},
    ]
    failures = [{"asset_id": "A1", "failed_at": "2026-01-03T10:00:00"}]
    result = evaluate_alerts(alerts, failures)
    assert result["precision"] == 0.5
    assert result["recall"] == 1.0
    assert result["median_lead_hours"] == 48.0
    assert result["false_alarm_rate"] == 0.5