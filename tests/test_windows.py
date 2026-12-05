import pytest

from features.windows import (compute_window_features, kurtosis_of, mean_of,
                              peak_of, slope_per_hour)
from tests.helpers import T0, make_sensor, series


def test_mean_and_peak():
    assert mean_of([2, 4, 6]) == 4
    assert peak_of([1, -9, 3]) == 9
    assert mean_of([]) is None and peak_of([]) is None


def test_kurtosis_known_value():
    # m2 = 2, m4 = 6.8  ->  6.8 / 4 = 1.7
    assert kurtosis_of([1, 2, 3, 4, 5]) == pytest.approx(1.7)


def test_kurtosis_is_high_for_a_spiky_signal():
    """T-07 (kurtosis): bearing damage makes spikes -> kurtosis well above 3."""
    smooth = [5.0, 5.1, 4.9, 5.0, 5.1, 4.9, 5.0, 5.0, 5.1, 4.9]
    spiky = smooth[:-1] + [15.0]
    assert kurtosis_of(spiky) > 3 > kurtosis_of([1, 2, 3, 4, 5, 6, 7, 8])


@pytest.mark.parametrize("values", [[], [1, 2, 3], [4, 4, 4, 4]])
def test_kurtosis_undefined_cases(values):
    assert kurtosis_of(values) is None


def test_slope_two_degrees_per_hour():
    sensor = make_sensor("temperature", "S002")
    readings = series(sensor, [60, 61, 62], step_seconds=1800)     # +1 C per 30 min
    assert slope_per_hour(readings) == pytest.approx(2.0)


def test_slope_needs_two_points_and_ignores_invalid():
    sensor = make_sensor("temperature", "S002")
    assert slope_per_hour(series(sensor, [60])) is None
    mixed = series(sensor, [60, 999, 62], step_seconds=3600)       # 999 is invalid
    assert slope_per_hour(mixed) == pytest.approx(1.0)


def test_compute_window_features_all_fields():
    vib = series(make_sensor("vibration_rms"), [4, 5, 6, 5, 4, 6])
    temp = series(make_sensor("temperature", "S002"), [60, 62], step_seconds=1800)
    cur = series(make_sensor("current", "S003"), [10, 14])

    feature = compute_window_features("A001", T0, vib, temp, cur)

    assert feature.asset_id == "A001"
    assert feature.vibration_rms == pytest.approx(5.0)
    assert feature.vibration_peak == 6
    assert feature.vibration_kurtosis is not None
    assert feature.temperature_mean == pytest.approx(61.0)
    assert feature.temperature_slope == pytest.approx(4.0)
    assert feature.current_mean == pytest.approx(12.0)
    assert feature.anomaly_score is None


def test_invalid_readings_are_excluded_from_features():
    """T-08 (invalid readings): 500 mm/s must not change the mean."""
    vib = series(make_sensor("vibration_rms"), [4, 6, 500])
    feature = compute_window_features("A001", T0, vib, [], [])
    assert feature.vibration_rms == pytest.approx(5.0)
    assert feature.vibration_peak == 6


def test_window_without_valid_vibration_gives_no_feature():
    vib = series(make_sensor("vibration_rms"), [500, -3])
    assert compute_window_features("A001", T0, vib, [], []) is None
    assert compute_window_features("A001", T0, [], [], []) is None
