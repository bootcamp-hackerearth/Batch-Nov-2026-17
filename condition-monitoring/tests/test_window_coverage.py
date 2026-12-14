"""One window coverage policy for the CLI and the API: no gap longer than one sampling interval."""

from datetime import datetime, timedelta

import pytest

import config
import main
import storage
from detection.health import check_sensor_health
from features.windows import arrival_buckets_complete

START = datetime(2026, 1, 1, 8, 0)
END = START + timedelta(hours=1)


def arrivals(step_seconds, skip=(), indicators=("vibration_rms", "temperature", "current")):
    count = int(3600 / step_seconds)
    stamps = [START + timedelta(seconds=step_seconds * i) for i in range(1, count + 1)]
    return {k: [s for j, s in enumerate(stamps) if j not in skip] for k in indicators}


def test_full_1hz_hour_is_complete():
    assert arrival_buckets_complete(arrivals(1), START, END)


def test_one_missing_second_makes_the_window_incomplete():
    assert not arrival_buckets_complete(arrivals(1, skip={1800}), START, END)


def test_a_missing_indicator_makes_the_window_incomplete():
    assert not arrival_buckets_complete(arrivals(1, indicators=("vibration_rms", "temperature")), START, END)


def test_the_reading_at_the_window_start_does_not_count():
    data = arrivals(1)
    data["current"] = [START] + data["current"][1:]
    assert not arrival_buckets_complete(data, START, END)


def test_a_slower_declared_sampling_interval_changes_the_bucket_size_not_the_rule(monkeypatch):
    assert not arrival_buckets_complete(arrivals(60), START, END)           # 1 Hz contract
    monkeypatch.setattr(config, "SAMPLE_INTERVAL_SECONDS", 60)
    assert arrival_buckets_complete(arrivals(60), START, END)
    assert not arrival_buckets_complete(arrivals(60, skip={10}), START, END)


def test_cli_windows_follow_the_same_policy(monkeypatch):
    monkeypatch.setattr(config, "SAMPLE_INTERVAL_SECONDS", 60)
    stop = START + timedelta(hours=3)
    monkeypatch.setattr(main, "_now", lambda: stop)
    rows = []
    for minute in range(0, 181):
        if minute == 90:
            continue                                       # one lost reading at 09:30
        for indicator in ("vibration_rms", "temperature", "current"):
            rows.append({"asset_id": "A1", "sensor_id": indicator, "indicator": indicator,
                         "ts": (START + timedelta(minutes=minute)).isoformat(), "value": 3.0 + minute * 1e-4,
                         "valid": True})
    storage.save_records("readings", rows)
    ends = [f.window_end for f in main._asset_windows({"asset_id": "A1", "class": "II"})]
    assert "2026-01-01T09:00:00" in ends                   # complete hour
    assert "2026-01-01T10:00:00" not in ends and "2026-01-01T10:20:00" not in ends  # hour holds the gap
    assert "2026-01-01T10:40:00" in ends


@pytest.mark.parametrize("interval,expect_stuck", [(1, False), (60, True)])
def test_stuck_detection_uses_the_same_sampling_interval(monkeypatch, interval, expect_stuck):
    monkeypatch.setattr(config, "SAMPLE_INTERVAL_SECONDS", interval)
    now = START + timedelta(hours=2)
    readings = [{"ts": (now - timedelta(minutes=m)).isoformat(), "value": 3.0, "valid": True}
                for m in range(0, 62)]
    assert (check_sensor_health(readings, now) == ["sensor_stuck"]) is expect_stuck
