from datetime import datetime, timezone, timedelta
from condition_monitoring.models_eval.evaluate import evaluate_model, should_promote

def test_precision_recall_and_lead_time():
    start = datetime(2026,1,1,tzinfo=timezone.utc)
    end = start + timedelta(days=30)
    alerts = [{"alert_id":"AL1","asset_id":"A1","raised_at":(start+timedelta(days=4)).isoformat()}]
    failures = [{"asset_id":"A1","failed_at":(start+timedelta(days=5)).isoformat()}]
    result = evaluate_model(alerts, failures, start, end)
    assert result["precision"] == 1.0
    assert result["recall"] == 1.0
    assert result["median_lead_hours"] == 24.0

def test_candidate_promoted_only_if_recall_improves_at_same_budget_rate():
    assert should_promote({"false_alarm_rate":0.1,"recall_at_budget":0.9},
                          {"false_alarm_rate":0.1,"recall_at_budget":0.8})
    assert not should_promote({"false_alarm_rate":0.2,"recall_at_budget":0.9},
                              {"false_alarm_rate":0.1,"recall_at_budget":0.8})


def test_isolation_forest_requires_fourteen_days_of_healthy_windows():
    import pytest
    from condition_monitoring.detection.anomaly import train_asset_model
    start = datetime(2026,1,1,tzinfo=timezone.utc)
    windows = [
        {"asset_id":"A1","window_end":(start+timedelta(days=d)).isoformat(),
         "vibration_rms":1+d*0.01,"vibration_peak":1.2,"vibration_kurtosis":1.5,
         "temperature_mean":40,"temperature_slope":0.1,"current_mean":5}
        for d in (0, 3, 7, 10)
    ]
    with pytest.raises(ValueError, match="14 days"):
        train_asset_model(windows, [], "A1")
