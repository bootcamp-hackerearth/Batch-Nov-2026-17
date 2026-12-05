from datetime import timedelta

from detection.health import check_sensor_health, silent_sensor_alert, stuck_sensor_alert
from ingest.readings import ReadingStore
from tests.helpers import T0, make_sensor, series


def test_silent_after_30_minutes():
    """T-03 silent sensor."""
    sensor = make_sensor()
    assert silent_sensor_alert(sensor, T0, T0 + timedelta(minutes=29)) is None
    alert = silent_sensor_alert(sensor, T0, T0 + timedelta(minutes=30))
    assert alert.type == "sensor_silent" and alert.indicator == "vibration_rms"


def test_sensor_that_never_reported_is_silent_not_healthy():
    assert silent_sensor_alert(make_sensor(), None, T0).type == "sensor_silent"


def test_stuck_after_60_minutes_of_identical_values():
    sensor = make_sensor()
    stuck_for_an_hour = series(sensor, [5.0] * 61)                 # 0..60 min
    assert stuck_sensor_alert(sensor, stuck_for_an_hour).type == "sensor_stuck"
    assert stuck_sensor_alert(sensor, series(sensor, [5.0] * 60)) is None   # only 59 min


def test_changing_values_are_not_stuck():
    sensor = make_sensor()
    values = [5.0] * 40 + [5.1] + [5.0] * 30
    assert stuck_sensor_alert(sensor, series(sensor, values)) is None


def test_check_sensor_health_per_sensor():
    healthy, dead = make_sensor("vibration_rms", "S001"), make_sensor("temperature", "S002")
    store = ReadingStore()
    for reading in series(healthy, [4.0 + (i % 3) * 0.1 for i in range(90)]):   # up to 08:29
        store.add(reading)
    for reading in series(dead, [60.0 + i * 0.1 for i in range(10)]):           # ends 08:09
        store.add(reading)

    now = T0 + timedelta(minutes=89)
    alerts = check_sensor_health([healthy, dead], store, now)
    assert [(a.type, a.indicator) for a in alerts] == [("sensor_silent", "temperature")]
