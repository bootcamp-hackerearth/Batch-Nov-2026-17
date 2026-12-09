from datetime import datetime, timezone, timedelta
from condition_monitoring.models_eval.evaluate import evaluate_model, should_promote

def test_unmatched_alert_is_false_alarm():
    start=datetime(2026,1,1,tzinfo=timezone.utc); end=start+timedelta(days=30)
    alerts=[{"alert_id":"AL1","asset_id":"A1","raised_at":(start+timedelta(days=3)).isoformat()}]
    result=evaluate_model(alerts,[],start,end)
    assert result["false_alarms"] == 1
    assert result["precision"] == 0

def test_no_test_failures_gives_zero_recall():
    start=datetime(2026,1,1,tzinfo=timezone.utc); end=start+timedelta(days=30)
    result=evaluate_model([],[],start,end)
    assert result["recall"] == 0
    assert result["median_lead_hours"] == 0

def test_model_not_promoted_when_recall_does_not_improve():
    assert not should_promote({"false_alarm_rate":0.1,"recall_at_budget":0.8},
                              {"false_alarm_rate":0.1,"recall_at_budget":0.8})
