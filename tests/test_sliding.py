from datetime import timedelta

import pytest

from features.sliding import build_windows, window_ends
from ingest.readings import ReadingStore
from tests.helpers import T0, make_sensor, series


def test_window_ends_every_ten_minutes_after_a_full_hour():
    first = T0 + timedelta(minutes=3)            # 08:03
    last = T0 + timedelta(minutes=100)           # 09:40
    ends = window_ends(first, last)
    assert ends[0] == T0 + timedelta(minutes=70)  # first full hour 09:03 -> 09:10
    assert ends[-1] == T0 + timedelta(minutes=100)
    assert all((b - a) == timedelta(minutes=10) for a, b in zip(ends, ends[1:]))


def test_build_windows_uses_only_the_last_hour():
    sensors = [make_sensor("vibration_rms")]
    store = ReadingStore()
    # 08:00-09:59, one reading per minute: value 2 up to 09:00, value 8 after
    for reading in series(sensors[0], [2.0] * 61 + [8.0] * 59):
        store.add(reading)

    features = build_windows("A001", sensors, store)

    assert features[0].vibration_rms == pytest.approx(2.0)          # window (08:00, 09:00]
    # last window (08:50, 09:50]: 10 readings of 2.0 and 50 readings of 8.0
    assert features[-1].vibration_rms == pytest.approx((10 * 2.0 + 50 * 8.0) / 60)
    assert [f.window_end for f in features] == sorted(f.window_end for f in features)


def test_build_windows_without_data_returns_empty_list():
    assert build_windows("A001", [make_sensor()], ReadingStore()) == []
