import pytest

from models.entities import (
    Asset, Sensor, Reading, WindowFeature,
    Alert, FailureEvent, ModelVersion,
    get_valid_values, display_readings
)

from models.records import (
    add_asset, search_asset, update_asset,
    delete_asset, demonstrate_records
)

from models.evaluate import (
    calculate_precision, calculate_recall,
    evaluate_model, generate_labelled_records,
    evaluate_records, should_promote_model,
    demonstrate_evaluation,
    demonstrate_generators,
    demonstrate_promotion
)


def test_asset():
    asset = Asset(
        " a001 ", " hydraulic pump ",
        "ii", "a", "2025-01-15"
    )

    assert asset.asset_id == "A001"
    assert asset.name == "Hydraulic Pump"
    assert asset.machine_class == "II"
    assert asset.criticality == "A"


def test_sensor():
    sensor = Sensor(
        " s001 ", " a001 ",
        " TEMPERATURE ", " C "
    )

    assert sensor.sensor_id == "S001"
    assert sensor.asset_id == "A001"
    assert sensor.indicator == "temperature"
    assert sensor.unit == "C"


def test_reading(now):
    reading = Reading(
        "s001", now.isoformat(), 5.2, True
    )

    assert reading.value == 5.2
    assert reading.valid is True

    assert reading.get_primary_key() == (
        "S001", now.isoformat()
    )


def test_valid_values(now):
    readings = [
        Reading("S001", now.isoformat(), 5.2, True),
        Reading("S001", now.isoformat(), -1, False)
    ]

    assert get_valid_values(readings) == [5.2]
    assert get_valid_values([]) == []


def test_window_feature(now):
    feature = WindowFeature(
        "a001", now.isoformat(),
        5.2, 6.8, 3.1, 65.0,
        0.5, 12.4, None
    )

    assert feature.asset_id == "A001"
    assert feature.vibration_rms == 5.2
    assert feature.anomaly_score is None


def test_alert(now):
    alert = Alert(
        "alt001", "a001", "THRESHOLD",
        "TEMPERATURE", now.isoformat()
    )

    assert alert.alert_id == "ALT001"
    assert alert.type == "threshold"
    assert alert.status == "new"
    assert alert.work_order_id is None


def test_failure_event(now):
    failure = FailureEvent(
        "f001", "a001",
        now.isoformat(), "BEARING"
    )

    assert failure.failure_id == "F001"
    assert failure.failure_mode == "bearing"


def test_model_version(now):
    model = ModelVersion(
        "v1.0", now.isoformat(),
        0.7, 0.85, 0.9, 48, False
    )

    assert model.version == "v1.0"
    assert model.threshold == 0.7
    assert model.promoted is False


def test_add_asset(inventory):
    assert add_asset(inventory, "A003", "Compressor")
    assert inventory["A003"] == "Compressor"

    assert not add_asset(
        inventory, "A003", "Motor"
    )


def test_search_asset(inventory):
    assert search_asset(
        inventory, "A001"
    ) == "Hydraulic Pump"

    assert search_asset(inventory, "A999") is None


def test_update_asset(inventory):
    assert update_asset(
        inventory, "A002", "Induction Motor"
    )

    assert inventory["A002"] == "Induction Motor"

    assert not update_asset(
        inventory, "A999", "Pump"
    )


def test_delete_asset(inventory):
    assert delete_asset(inventory, "A001")
    assert "A001" not in inventory
    assert not delete_asset(inventory, "A999")


@pytest.mark.parametrize(
    "correct,total,expected",
    [
        (8, 10, 0.8),
        (0, 10, 0.0),
        (10, 10, 1.0),
        (0, 0, 0.0)
    ]
)
def test_evaluation_metrics(correct, total, expected):
    assert calculate_precision(
        correct, total
    ) == pytest.approx(expected)

    assert calculate_recall(
        correct, total
    ) == pytest.approx(expected)


def test_evaluate_model():
    assert evaluate_model(8, 10, 8, 10) == {
        "precision": 0.8,
        "recall": 0.8
    }


def test_generator():
    records = generate_labelled_records([
        ("A001", True, True)
    ])

    assert next(records) == {
        "asset_id": "A001",
        "failed": True,
        "alerted": True
    }

    with pytest.raises(StopIteration):
        next(records)


def test_evaluate_records():
    sample = (
        [("A001", True, True)] * 8
        + [("A001", True, False)] * 2
        + [("A002", False, True)] * 2
    )

    result = evaluate_records(
        generate_labelled_records(sample)
    )

    assert result["precision"] == pytest.approx(0.8)
    assert result["recall"] == pytest.approx(0.8)


def test_empty_evaluation():
    assert evaluate_records(iter([])) == {
        "precision": 0.0,
        "recall": 0.0
    }


@pytest.mark.parametrize(
    "candidate,rate,expected",
    [
        (0.9, 0.1, True),
        (0.8, 0.1, False),
        (0.7, 0.1, False),
        (0.9, 0.2, False)
    ]
)
def test_model_promotion(candidate, rate, expected):
    assert should_promote_model(
        0.8, candidate, 0.1, rate
    ) is expected


def test_invalid_promotion_metrics():
    with pytest.raises(ValueError):
        should_promote_model(0.8, 1.2, 0.1, 0.1)


@pytest.mark.parametrize(
    "demo,expected",
    [
        (display_readings, "READING DETAILS"),
        (demonstrate_records, "ASSET INVENTORY"),
        (demonstrate_evaluation, "Precision:"),
        (demonstrate_generators, "GENERATOR-BASED"),
        (demonstrate_promotion, "Eligible for promotion:")
    ]
)
def test_model_demonstrations(demo, expected, capsys):
    demo()

    assert expected in capsys.readouterr().out
