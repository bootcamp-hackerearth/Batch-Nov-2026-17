from datetime import timedelta

from budget.false_alarms import count_false_alarms
from data.simulator import simulate_readings
from ingest.readings import ReadingStore
from models.entities import Alert
from pipeline import run_pipeline
from tests.helpers import T0, make_asset, make_sensor


def sensors():
    return [make_sensor("vibration_rms", "S001"), make_sensor("temperature", "S002"),
            make_sensor("current", "S003")]


def loaded_store(minutes, degrade_after=None, bad_every=997):
    store = ReadingStore()
    for reading in simulate_readings(sensors(), T0, minutes, degrade_after,
                                     interval_seconds=10, bad_every=bad_every):
        store.add(reading)
    return store


def test_healthy_asset_raises_no_alert():
    result = run_pipeline(make_asset(), sensors(), loaded_store(180), T0 + timedelta(minutes=180))
    assert result["features"] and result["alerts"] == []


def test_degrading_asset_raises_threshold_and_anomaly_alerts():
    result = run_pipeline(make_asset(), sensors(), loaded_store(240, degrade_after=60),
                          T0 + timedelta(minutes=240))
    assert {"threshold", "anomaly"} <= {a.type for a in result["alerts"]}


def test_invalid_simulated_glitches_are_stored_but_do_not_hit_the_features():
    store = loaded_store(120, bad_every=50)                        # glitch (-5) every 50 readings
    assert store.count("S001") > len(store.get("S001"))            # invalid ones are stored...
    result = run_pipeline(make_asset(), sensors(), store, T0 + timedelta(minutes=120))
    assert all(f.vibration_peak < 5 for f in result["features"])   # ...but never used (-5 would give peak 5)
    assert all(2.9 < f.vibration_rms < 3.1 for f in result["features"])


def test_silent_sensor_shows_up_in_the_pipeline():
    result = run_pipeline(make_asset(), sensors(), loaded_store(120), T0 + timedelta(minutes=200))
    assert "sensor_silent" in {a.type for a in result["alerts"]}


def test_exceeded_false_alarm_budget_raises_threshold_and_creates_review():
    now = T0 + timedelta(days=2)
    history = [Alert(f"ALT{i}", "A001", "anomaly", "anomaly_score",
                     (now - timedelta(hours=i)).isoformat(), status="false_alarm")
               for i in range(1, 4)]
    result = run_pipeline(make_asset(), sensors(), loaded_store(120), now, past_alerts=history)
    assert result["anomaly_threshold"] == 0.75
    assert result["review_task"]["false_alarms_last_7_days"] == count_false_alarms(history, "A001", now)
