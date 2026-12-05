import pytest

from errors import InvalidReadingError
from ingest.readings import (ReadingStore, build_reading, check_sample_rate,
                             ingest_batch, to_datetime)
from tests.helpers import T0, make_sensor, series


def test_build_reading_sets_valid_flag():
    sensor = make_sensor("vibration_rms")
    assert build_reading(sensor, T0, 5.0).valid is True
    assert build_reading(sensor, T0, 250.0).valid is False


@pytest.mark.parametrize("ts, value", [("not-a-date", 1.0), (T0, "abc"), (T0, None)])
def test_build_reading_rejects_unparseable_input(ts, value):
    with pytest.raises(InvalidReadingError):
        build_reading(make_sensor(), ts, value)


def test_to_datetime_accepts_string_and_datetime():
    assert to_datetime(T0) == T0
    assert to_datetime(T0.isoformat()) == T0


def test_store_rejects_duplicate_primary_key():
    store = ReadingStore()
    reading = build_reading(make_sensor(), T0, 5.0)
    assert store.add(reading) is True
    assert store.add(reading) is False
    assert store.count() == 1


def test_store_get_window_excludes_start_includes_end_and_skips_invalid():
    sensor = make_sensor()
    store = ReadingStore()
    for reading in series(sensor, [1.0, 2.0, 999.0, 4.0, 5.0]):   # 999 is invalid
        store.add(reading)

    from datetime import timedelta
    got = store.get("S001", start=T0, end=T0 + timedelta(minutes=3))
    assert [r.value for r in got] == [2.0, 4.0]                    # start excluded, 999 skipped
    assert len(store.get("S001", only_valid=False)) == 5


def test_store_keeps_time_order_when_added_out_of_order():
    sensor = make_sensor()
    readings = series(sensor, [1.0, 2.0, 3.0])
    store = ReadingStore()
    for reading in reversed(readings):
        store.add(reading)
    assert [r.value for r in store.get("S001")] == [1.0, 2.0, 3.0]
    assert store.last_timestamp("S001") == to_datetime(readings[-1].ts)


def test_ingest_batch_summary():
    sensors = {"S001": make_sensor()}
    store = ReadingStore()
    rows = [
        {"sensor_id": "s001", "ts": T0.isoformat(), "value": 5.0},      # ok (id is normalised)
        {"sensor_id": "S001", "ts": T0.isoformat(), "value": 5.0},      # duplicate
        {"sensor_id": "S001", "ts": "2026-12-03T08:01:00+05:30", "value": 500.0},  # invalid, stored
        {"sensor_id": "S999", "ts": T0.isoformat(), "value": 1.0},      # unknown sensor
        {"sensor_id": "S001", "ts": "garbage", "value": 1.0},           # unparseable
    ]
    summary = ingest_batch(store, sensors, rows)
    assert summary == {
        "received": 5, "accepted": 2, "stored_invalid": 1,
        "duplicates": 1, "rejected": 1, "unknown_sensors": ["S999"],
    }


def test_sample_rate_one_hertz():
    sensor = make_sensor()
    assert check_sample_rate(series(sensor, [1, 2, 3, 4], step_seconds=1)) is True
    assert check_sample_rate(series(sensor, [1, 2, 3, 4], step_seconds=2)) is False
    assert check_sample_rate(series(sensor, [1])) is False
