from features.windows import calculate_window_features


def test_window_feature_mean_peak_and_temp_mean():
    rows = [
        {"indicator": "vibration_rms", "value": 2.0, "ts": "2026-01-01T10:00:00", "valid": True},
        {"indicator": "vibration_rms", "value": 4.0, "ts": "2026-01-01T10:10:00", "valid": True},
        {"indicator": "temperature", "value": 60.0, "ts": "2026-01-01T10:00:00", "valid": True},
        {"indicator": "temperature", "value": 80.0, "ts": "2026-01-01T10:10:00", "valid": True},
        {"indicator": "current", "value": 8.0, "ts": "2026-01-01T10:10:00", "valid": True},
    ]
    feature = calculate_window_features("A1", rows)
    assert feature.vibration_rms == 3.0
    assert feature.vibration_peak == 4.0
    assert feature.temperature_mean == 70.0
    assert feature.current_mean == 8.0


def test_invalid_readings_are_excluded_from_features():
    rows = [
        {"indicator": "vibration_rms", "value": 3.0, "ts": "2026-01-01T10:00:00", "valid": True},
        {"indicator": "vibration_rms", "value": 100.0, "ts": "2026-01-01T10:01:00", "valid": False},
    ]
    assert calculate_window_features("A1", rows).vibration_rms == 3.0