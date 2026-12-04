import pytest
from models.entities import Alert, Reading
from features.windows import (
    count_characters,
    count_alert_types,
    group_alerts_by_asset,
    count_report_words,
    create_leaderboard,
    calculate_kurtosis,
    calculate_temperature_slope,
    calculate_window_features,
    calculate_valid_window_features,
    demonstrate_collections,
    demonstrate_window_features
)


@pytest.fixture
def alerts(now):
    return [
        Alert("ALT001", "A001", "threshold",
              "temperature", now.isoformat()),

        Alert("ALT002", "A001", "anomaly",
              "vibration_rms", now.isoformat()),

        Alert("ALT003", "A002", "threshold",
              "temperature", now.isoformat())
    ]


def test_character_count():
    assert count_characters("Pump") == {
        "p": 2, "u": 1, "m": 1
    }


def test_alert_count(alerts):
    assert count_alert_types(alerts) == {
        "threshold": 2,
        "anomaly": 1
    }


def test_group_alerts(alerts):
    result = group_alerts_by_asset(alerts)

    assert result["A001"] == [
        "threshold", "anomaly"
    ]


def test_report_words(tmp_path):
    report = tmp_path / "report.txt"

    report.write_text(
        "pump motor pump",
        encoding="utf-8"
    )

    assert count_report_words(report) == [
        ("pump", 2), ("motor", 1)
    ]


def test_missing_report(tmp_path):
    with pytest.raises(FileNotFoundError):
        count_report_words(tmp_path / "missing.txt")


def test_leaderboard(alerts):
    result = create_leaderboard(alerts)

    assert result[0].asset_id == "A001"
    assert result[0].alert_count == 2
    assert create_leaderboard([]) == []


@pytest.mark.parametrize(
    "values,expected",
    [
        ([], None),
        ([5, 5, 5], None),
        ([5, 7], 1.0),
        ([5, 6, 7, 8], 1.64)
    ]
)
def test_kurtosis(values, expected):
    result = calculate_kurtosis(values)

    if expected is None:
        assert result is None
    else:
        assert result == pytest.approx(expected)


def test_temperature_slope():
    assert calculate_temperature_slope(
        [0, 1, 2], [60, 65, 70]
    ) == pytest.approx(5.0)


def test_slope_edge_cases():
    assert calculate_temperature_slope([], []) is None

    assert calculate_temperature_slope(
        [0, 0], [60, 65]
    ) is None

    with pytest.raises(ValueError):
        calculate_temperature_slope(
            [0, 1], [60]
        )


def test_window_features(now):
    feature = calculate_window_features(
        "A001", now.isoformat(),
        [5, 6, 7, 8],
        [60, 62, 64, 66],
        [12, 13, 14, 15],
        [0, 0.25, 0.5, 0.75]
    )

    assert feature.vibration_rms == 6.5
    assert feature.vibration_peak == 8
    assert feature.temperature_mean == 63
    assert feature.temperature_slope == pytest.approx(8)
    assert feature.current_mean == 13.5


def test_invalid_reading_exclusion(now):
    readings = [
        Reading("S001", now.isoformat(), 5, True),
        Reading("S001", now.isoformat(), -1, False),
        Reading("S001", now.isoformat(), 7, True),
        Reading("S001", now.isoformat(), 1000, True)
    ]

    feature = calculate_valid_window_features(
        "A001", now.isoformat(),
        readings, [], []
    )

    assert feature.vibration_rms == 6
    assert feature.vibration_peak == 7


def test_empty_window(now):
    feature = calculate_valid_window_features(
        "A001", now.isoformat(), [], [], []
    )

    assert feature.vibration_rms is None
    assert feature.temperature_mean is None
    assert feature.current_mean is None


def test_collections_demo(capsys):
    demonstrate_collections()

    assert "ASSET ALERT LEADERBOARD" in (
        capsys.readouterr().out
    )


def test_window_demo(capsys):
    demonstrate_window_features()

    assert "WINDOW FEATURE CALCULATIONS" in (
        capsys.readouterr().out
    )
