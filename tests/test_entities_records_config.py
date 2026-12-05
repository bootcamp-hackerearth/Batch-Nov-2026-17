from pathlib import Path

import pytest

import config
from demos.day07_collections import (count_alert_types, count_characters,
                                     count_report_words, create_leaderboard,
                                     group_alerts_by_asset)
from models.entities import (Alert, Asset, FailureEvent, ModelVersion, Reading,
                             Sensor, WindowFeature, get_valid_values)
from models.records import add_asset, delete_asset, search_asset, update_asset


# ---- config.py (Day 3) -----------------------------------------------------
def test_config_defaults_match_the_rules():
    assert config.VIB_LIMIT_CLASS_II == 7.1       # R-01
    assert config.VIB_LIMIT_CLASS_I == 4.5        # R-01
    assert config.TEMP_LIMIT_C == 85              # R-02
    assert config.ANOMALY_SCORE == 0.70           # R-03
    assert config.SILENT_MINUTES == 30            # R-04
    assert config.STUCK_MINUTES == 60             # R-04
    assert config.FALSE_ALARM_BUDGET_WEEK == 2    # R-05
    assert config.DATABASE_URL


# ---- entities.py (Days 4-7) ------------------------------------------------
def test_asset_cleans_its_input():
    asset = Asset(" a001 ", " hydraulic pump ", "ii", "a", " 2025-01-15 ")
    assert (asset.asset_id, asset.name, asset.machine_class, asset.criticality,
            asset.installed_on) == ("A001", "Hydraulic Pump", "II", "A", "2025-01-15")


def test_sensor_cleans_its_input():
    sensor = Sensor(" s001 ", "a001", "VIBRATION_RMS", " mm/s ")
    assert (sensor.sensor_id, sensor.asset_id, sensor.indicator, sensor.unit) == \
        ("S001", "A001", "vibration_rms", "mm/s")


def test_reading_primary_key_and_valid_values():
    readings = [Reading("s001", "t1", 5.0, True), Reading("S001", "t2", -2.0, False)]
    assert readings[0].get_primary_key() == ("S001", "t1")
    assert get_valid_values(readings) == [5.0]


def test_window_feature_holds_all_fields():
    feature = WindowFeature("a001", "t", 1, 2, 3, 4, 5, 6, 0.4)
    assert feature.asset_id == "A001" and feature.anomaly_score == 0.4


def test_alert_defaults_and_normalising():
    alert = Alert("alt1", "a001", "Threshold", "Vibration_RMS", "t")
    assert (alert.alert_id, alert.type, alert.indicator, alert.status) == \
        ("ALT1", "threshold", "vibration_rms", "new")
    assert alert.work_order_id is None and alert.reviewed_by is None


def test_failure_event_and_model_version():
    failure = FailureEvent("f1", "a001", "t", "Bearing")
    assert (failure.failure_id, failure.failure_mode) == ("F1", "bearing")
    model = ModelVersion(" v1 ", "t", 0.7, 0.8, 0.9, 48.0, False)
    assert model.version == "v1" and model.promoted is False


# ---- records.py (Day 6): inventory CRUD ------------------------------------
def test_inventory_add_search_update_delete():
    inventory = {}
    assert add_asset(inventory, "A001", "Pump") is True
    assert add_asset(inventory, "A001", "Other") is False        # duplicate
    assert search_asset(inventory, "A001") == "Pump"
    assert search_asset(inventory, "A999") is None
    assert update_asset(inventory, "A001", "Motor") is True
    assert update_asset(inventory, "A999", "x") is False
    assert delete_asset(inventory, "A001") is True
    assert delete_asset(inventory, "A001") is False
    assert inventory == {}


# ---- demos/day07_collections.py (Day 7 guided exercise) --------------------
ALERTS = [
    Alert("A1", "A001", "threshold", "vibration_rms", "t"),
    Alert("A2", "A001", "anomaly", "temperature", "t"),
    Alert("A3", "A002", "threshold", "temperature", "t"),
]


def test_count_characters():
    assert count_characters("Pump")["p"] == 2


def test_count_and_group_alerts():
    assert count_alert_types(ALERTS) == {"threshold": 2, "anomaly": 1}
    assert dict(group_alerts_by_asset(ALERTS)) == {
        "A001": ["threshold", "anomaly"], "A002": ["threshold"]}


def test_leaderboard_is_sorted_by_alert_count():
    board = create_leaderboard(ALERTS)
    assert [(row.asset_id, row.alert_count) for row in board] == [("A001", 2), ("A002", 1)]


def test_top_words_of_a_text_file():
    report = Path(__file__).resolve().parent.parent / "data" / "maintenance_report.txt"
    top = count_report_words(str(report))
    assert top[0] == ("pump", 3)
    assert len(top) <= 10
