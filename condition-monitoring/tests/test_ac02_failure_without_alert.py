"""BRD AC-02: a failure recorded with no prior alert triggers a model review."""

from datetime import datetime, timedelta

import pytest

import main
import storage
from config import DATA_FILES

NOW = datetime(2026, 1, 10, 10)
ASSET = {"asset_id": "A1", "name": "Motor", "class": "II", "criticality": "A"}


@pytest.fixture(autouse=True)
def isolated_data(monkeypatch, tmp_path):
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    monkeypatch.setattr(storage, "DATA_FILES", {k: tmp_path / p.name for k, p in DATA_FILES.items()})
    monkeypatch.setattr(main, "_now", lambda: NOW)
    storage.save_records("assets", [ASSET])


def record(monkeypatch, failed_at):
    answers = iter(["A1", failed_at.isoformat(), "bearing"])
    monkeypatch.setattr(main, "_prompt", lambda *a, **k: next(answers))
    main.record_failure()


def test_failure_without_a_prior_alert_creates_a_model_review(monkeypatch):
    record(monkeypatch, NOW - timedelta(days=1))
    reviews = storage.load_records("reviews")
    assert len(storage.load_records("failures")) == 1
    assert len(reviews) == 1 and reviews[0]["reason"] == "failure without prior alert"


def test_failure_with_an_alert_in_the_previous_14_days_needs_no_review(monkeypatch):
    storage.save_records("alerts", [{"alert_id": "a", "asset_id": "A1", "type": "anomaly",
                                     "indicator": "anomaly_score", "status": "new",
                                     "raised_at": (NOW - timedelta(days=5)).isoformat()}])
    record(monkeypatch, NOW - timedelta(days=1))
    assert storage.load_records("reviews") == []


def test_a_sensor_alert_does_not_count_as_a_warning(monkeypatch):
    storage.save_records("alerts", [{"alert_id": "a", "asset_id": "A1", "type": "sensor_silent",
                                     "indicator": "vibration_rms", "status": "new",
                                     "raised_at": (NOW - timedelta(days=5)).isoformat()}])
    record(monkeypatch, NOW - timedelta(days=1))
    assert len(storage.load_records("reviews")) == 1


def test_future_failure_is_refused(monkeypatch):
    record(monkeypatch, NOW + timedelta(days=1))
    assert storage.load_records("failures") == []
