"""Regression: a confirmed alert must not block new alerts after the machine recovers."""

from datetime import datetime, timedelta

from detection.replay import replay
from models.entities import WindowFeature

START = datetime(2026, 1, 1, 1, 0)
ASSET = {"asset_id": "M", "class": "II", "criticality": "A"}


def _feature(index, vibration):
    end = (START + timedelta(minutes=10 * index)).isoformat()
    return WindowFeature("M", end, vibration, vibration, 0, 60, 0, 5)


def _confirm_all(alerts):
    for alert in alerts:
        alert["status"] = "confirmed"


def test_new_fault_after_24_hours_normal_raises_a_new_alert():
    values = [7.5] * 3 + [2.0] * (6 * 30) + [7.5] * 3
    features = [_feature(i, v) for i, v in enumerate(values)]
    alerts = []
    replay(features[:3], ASSET, alerts, lambda _: 0.7)
    _confirm_all(alerts)
    replay(features, ASSET, alerts, lambda _: 0.7)
    threshold_alerts = [a for a in alerts if a["type"] == "threshold"]
    assert len(threshold_alerts) == 2
    assert threshold_alerts[1]["raised_at"] > threshold_alerts[0]["raised_at"]


def test_confirmed_alert_still_blocks_duplicates_while_fault_continues():
    features = [_feature(i, 7.5) for i in range(12)]
    alerts = []
    replay(features[:3], ASSET, alerts, lambda _: 0.7)
    _confirm_all(alerts)
    replay(features, ASSET, alerts, lambda _: 0.7)
    assert len([a for a in alerts if a["type"] == "threshold"]) == 1


def test_short_recovery_under_24_hours_does_not_reopen():
    values = [7.5] * 3 + [2.0] * 12 + [7.5] * 3      # only 2 hours normal
    features = [_feature(i, v) for i, v in enumerate(values)]
    alerts = []
    replay(features[:3], ASSET, alerts, lambda _: 0.7)
    _confirm_all(alerts)
    replay(features, ASSET, alerts, lambda _: 0.7)
    assert len([a for a in alerts if a["type"] == "threshold"]) == 1
