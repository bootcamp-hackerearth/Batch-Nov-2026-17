from datetime import timedelta
from unittest.mock import patch

import pytest
import requests

from models.entities import Sensor, Reading

from ingest.validity import is_valid_reading
from ingest.health import check_sensor_health

from ingest.readings import (
    SensorIngestion,
    ReadingBuffer,
    demonstrate_ingestion
)

from ingest.api_client import (
    fetch_json, demonstrate_api
)


@pytest.mark.parametrize(
    "indicator,value,expected",
    [
        ("vibration_rms", 0, True),
        ("vibration_rms", 100, True),
        ("vibration_rms", -1, False),
        ("vibration_rms", 101, False),
        ("temperature", -20, True),
        ("temperature", 150, True),
        ("temperature", -21, False),
        ("temperature", 151, False),
        ("current", 12.4, True)
    ]
)
def test_reading_validation(indicator, value, expected):
    assert is_valid_reading(
        indicator, value
    ) is expected


def test_unsupported_indicator():
    with pytest.raises(ValueError):
        is_valid_reading("unknown", 5)


def test_sensor_ingestion(now, capsys):
    sensor = Sensor(
        "S001", "A001", "vibration_rms", "mm/s"
    )

    ingestion = SensorIngestion(sensor)

    reading = ingestion.ingest(
        now.isoformat(), 5.2
    )

    assert reading.valid

    ingestion.ingest(now.isoformat(), -1)

    assert ingestion.valid_values() == [5.2]

    ingestion.display_readings()

    assert "S001" in capsys.readouterr().out


def test_class_method():
    ingestion = SensorIngestion.from_string(
        "S001,A001,temperature,C"
    )

    assert ingestion.sensor.indicator == "temperature"


def test_static_method():
    assert SensorIngestion.validate(
        "temperature", 65
    )

    assert not SensorIngestion.validate(
        "temperature", 151
    )


def test_reading_buffer(now, capsys):
    buffer = ReadingBuffer()

    reading = Reading(
        "S001", now.isoformat(), 5.2, True
    )

    buffer.add(reading)

    assert buffer.remove() is reading

    buffer.display_history()

    output = capsys.readouterr().out

    assert "Added" in output
    assert "Removed" in output

    with pytest.raises(ValueError):
        buffer.remove()


@pytest.mark.parametrize(
    "minutes,expected",
    [
        (29, None),
        (30, "sensor_silent"),
        (31, "sensor_silent")
    ]
)
def test_sensor_silence(now, minutes, expected):
    reading = Reading(
        "S001",
        (now - timedelta(minutes=minutes)).isoformat(),
        5.2, True
    )

    assert check_sensor_health(
        [reading], now
    ) == expected


@pytest.mark.parametrize(
    "minutes,expected",
    [
        (59, None),
        (60, "sensor_stuck")
    ]
)
def test_sensor_stuck(now, minutes, expected):
    readings = [
        Reading(
            "S001",
            (now - timedelta(minutes=i)).isoformat(),
            5.2, True
        )
        for i in range(minutes, -1, -1)
    ]

    assert check_sensor_health(
        readings, now
    ) == expected


def test_empty_sensor_history(now):
    assert check_sensor_health([], now) is None


def test_fetch_json():
    with patch("ingest.api_client.requests.get") as get:
        get.return_value.json.return_value = {
            "sensor_id": "S001"
        }

        result = fetch_json(
            "https://example.com/readings"
        )

        assert result["sensor_id"] == "S001"

        get.assert_called_once_with(
            "https://example.com/readings",
            timeout=10
        )

        get.return_value.raise_for_status.assert_called_once()


def test_http_error():
    with patch("ingest.api_client.requests.get") as get:
        get.return_value.raise_for_status.side_effect = (
            requests.HTTPError("HTTP error")
        )

        with pytest.raises(requests.HTTPError):
            fetch_json("https://example.com")


def test_api_timeout(capsys):
    with patch(
        "ingest.api_client.requests.get",
        side_effect=requests.Timeout("Test timeout")
    ):
        demonstrate_api()

    assert "Unable to retrieve JSON" in (
        capsys.readouterr().out
    )


def test_api_success(capsys):
    with patch(
        "ingest.api_client.fetch_json",
        return_value={"sensor_id": "S001"}
    ):
        demonstrate_api()

    assert "JSON received successfully" in (
        capsys.readouterr().out
    )


def test_ingestion_demo(capsys):
    demonstrate_ingestion()

    assert "SENSOR INGESTION" in (
        capsys.readouterr().out
    )
