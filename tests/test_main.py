import pytest

from errors import InvalidReadingError
from ingest.readings import ReadingStore, build_reading
from main import add_readings
from tests.helpers import make_sensor

GOOD = "2026-12-03T08:00:00+05:30"


@pytest.mark.parametrize("bad_ts", [
    "abc", "", None,
    "03-12-2026 08:00",                 # wrong order
    "2026-13-45T08:00:00+05:30",        # impossible month/day
    "2026-12-03 08:00",                 # no time zone  (BUG-006)
    "2026-12-03",                       # date only, no time zone
])
def test_build_reading_rejects_bad_timestamps(bad_ts):
    with pytest.raises(InvalidReadingError):
        build_reading(make_sensor(), bad_ts, 5.0)


def test_build_reading_accepts_utc_z_and_offsets():
    assert build_reading(make_sensor(), "2026-12-03T02:30:00+00:00", 5.0).valid
    assert build_reading(make_sensor(), GOOD, 5.0).valid


def run_session(answers):
    """Feed scripted answers to add_readings and collect what it prints."""
    store, messages, queue = ReadingStore(), [], iter(answers)
    added = add_readings(store, {"S001": make_sensor()},
                         ask=lambda prompt: next(queue), show=messages.append)
    return store, messages, added


def test_add_readings_stores_valid_input():
    store, messages, added = run_session(["s001", GOOD, "5.2", "done"])
    assert added == 1 and store.count() == 1
    assert messages[0].startswith("Added S001")


def test_add_readings_rejects_bad_timestamp_and_stores_nothing():
    store, messages, added = run_session(["S001", "2026-12-03 08:00", "5.2", "done"])
    assert added == 0 and store.count() == 0
    assert "time zone" in messages[0]


def test_add_readings_keeps_asking_after_a_rejection():
    answers = ["S001", "not-a-date", "5.2",       # rejected
               "S001", GOOD, "5.2",               # accepted
               "done"]
    store, messages, added = run_session(answers)
    assert added == 1 and store.count() == 1
    assert messages[0].startswith("Rejected") and messages[1].startswith("Added")


def test_add_readings_rejects_unknown_sensor_bad_value_and_duplicates():
    answers = ["S999",                            # unknown sensor
               "S001", GOOD, "abc",               # value not a number
               "S001", GOOD, "5.0",               # ok
               "S001", GOOD, "6.0",               # duplicate (same sensor + time)
               "S001", "2026-12-03T08:01:00+05:30", "500",   # out of range -> stored invalid
               "done"]
    store, messages, added = run_session(answers)
    assert added == 2 and store.count() == 2
    assert "unknown sensor" in messages[0]
    assert "number" in messages[1]
    assert "already exists" in messages[3]
    assert "INVALID" in messages[4]