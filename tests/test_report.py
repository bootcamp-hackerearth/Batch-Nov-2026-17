from datetime import timedelta

import pytest

from models.entities import Alert, FailureEvent
from tests.helpers import T0, make_asset
from models.report import evaluate_detector, lead_times_hours, median_lead_by_class


def alert(n, day, asset_id="A001", status="confirmed", kind="threshold"):
    when = (T0 + timedelta(days=day)).isoformat()
    return Alert(f"ALT{n}", asset_id, kind, "vibration_rms", when, status=status)


def failure(n, day, asset_id="A001"):
    when = (T0 + timedelta(days=day)).isoformat()
    return FailureEvent(f"F{n}", asset_id, when, "bearing")


def test_lead_time_uses_first_confirmed_alert():
    alerts = [alert(1, 0), alert(2, 3), alert(3, 1, status="new")]   # day 1 alert unconfirmed
    leads = lead_times_hours(alerts, [failure(1, 5)])
    assert leads == {"F1": 5 * 24}                                    # from day 0, not day 1


def test_median_lead_time_per_asset_class():
    assets = {"A001": make_asset("II", asset_id="A001"),
              "A002": make_asset("II", asset_id="A002"),
              "A003": make_asset("I", asset_id="A003")}
    alerts = [alert(1, 0, "A001"), alert(2, 0, "A002"), alert(3, 0, "A003")]
    failures = [failure(1, 1, "A001"), failure(2, 3, "A002"), failure(3, 2, "A003")]
    result = median_lead_by_class(alerts, failures, assets)
    assert result == {"II": 48.0, "I": 48.0}                          # median of 24 h and 72 h


def test_detector_is_compared_with_the_threshold_baseline():
    assets = {"A001": make_asset()}
    detector = [alert(1, 0, kind="anomaly"), alert(2, 0, kind="threshold")]
    baseline = [alert(2, 0, kind="threshold")]
    report = evaluate_detector(detector, baseline, [failure(1, 2)], assets)
    assert report["detector"]["recall"] == report["baseline"]["recall"] == 1.0
    assert report["detector"]["tp"] == 2 and report["baseline"]["tp"] == 1
