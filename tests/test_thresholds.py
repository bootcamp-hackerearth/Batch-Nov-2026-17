import pytest

from detection.thresholds import temperature_alerts, vibration_alerts, vibration_limit
from tests.helpers import features_every_10_min, make_asset, make_feature


@pytest.mark.parametrize("machine_class, limit", [("II", 7.1), ("I", 4.5), (" ii ", 7.1)])
def test_vibration_limit_by_class(machine_class, limit):
    assert vibration_limit(machine_class) == limit


def test_unknown_machine_class_is_an_error():
    with pytest.raises(ValueError):
        vibration_limit("IV")


def test_vibration_alert_after_three_consecutive_windows():
    """T-01 threshold: Class II, 3 windows above 7.1 -> one alert at the 3rd window."""
    asset = make_asset("II")
    features = features_every_10_min(vibrations=[7.2, 7.5, 7.3])
    alerts = vibration_alerts(asset, features)
    assert len(alerts) == 1
    assert alerts[0].type == "threshold" and alerts[0].indicator == "vibration_rms"
    assert alerts[0].raised_at == features[2].window_end


def test_single_window_above_limit_does_not_alert():
    """T-02 persistence: one spike is not an alert."""
    asset = make_asset("II")
    assert vibration_alerts(asset, features_every_10_min(vibrations=[9.0, 3.0, 3.0])) == []


def test_two_windows_then_a_dip_does_not_alert():
    asset = make_asset("II")
    assert vibration_alerts(asset, features_every_10_min(vibrations=[8, 8, 3, 8])) == []


def test_exactly_at_the_limit_is_not_above_it():
    asset = make_asset("II")
    assert vibration_alerts(asset, features_every_10_min(vibrations=[7.1, 7.1, 7.1])) == []


def test_class_one_uses_the_lower_limit():
    features = features_every_10_min(vibrations=[5.0, 5.0, 5.0])
    assert len(vibration_alerts(make_asset("I"), features)) == 1
    assert vibration_alerts(make_asset("II"), features) == []


def test_a_gap_between_windows_breaks_the_run():
    asset = make_asset("II")
    features = [make_feature(0, 8), make_feature(10, 8), make_feature(30, 8)]  # 20 min gap
    assert vibration_alerts(asset, features) == []


def test_temperature_alert_needs_three_windows_above_85():
    asset = make_asset("II")
    assert len(temperature_alerts(asset, features_every_10_min(temperatures=[86, 90, 88]))) == 1
    assert temperature_alerts(asset, features_every_10_min(temperatures=[85, 90, 88])) == []
