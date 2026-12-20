"""Edge cases of the two rules (pure functions) and of rule runs."""
from datetime import datetime, timedelta

from app.models import Alert
from app.rules import find_threshold_alert, find_trend_alert
from tests.helpers import START, add_asset, add_readings, add_thresholds, end_of, run

STEP = timedelta(minutes=10)


def series(values, start=START):
    return [(start + STEP * n, v) for n, v in enumerate(values)]


# ---- threshold rule ----
def test_run_of_three_above_the_limit():
    assert find_threshold_alert(series([1, 7.2, 7.3, 7.4]), 7.1, 3, STEP) == (START + STEP, START + STEP * 3)


def test_value_equal_to_the_limit_is_not_above():
    assert find_threshold_alert(series([7.1, 7.1, 7.1]), 7.1, 3, STEP) is None


def test_a_low_reading_resets_the_run():
    assert find_threshold_alert(series([8, 8, 1, 8, 8]), 7.1, 3, STEP) is None


def test_a_gap_in_time_breaks_the_run():
    readings = series([8, 8]) + [(START + STEP * 3, 8)]          # the 20-minute step leaves a gap
    assert find_threshold_alert(readings, 7.1, 3, STEP) is None


def test_a_new_run_can_start_after_a_gap():
    readings = series([8]) + series([8, 8, 8], start=START + STEP * 5)
    assert find_threshold_alert(readings, 7.1, 3, STEP) == (START + STEP * 5, START + STEP * 7)


# ---- trend rule ----
def test_trend_needs_150_readings():
    assert find_trend_alert(series([10.0] * 143 + [30.0] * 6), START, 1.3, 6, 144) is None


def test_trend_exactly_at_the_factor_does_not_alert():
    assert find_trend_alert(series([10.0] * 144 + [13.0] * 6), START, 1.3, 6, 144) is None


def test_trend_ignores_a_zero_day_mean():
    assert find_trend_alert(series([0.0] * 144 + [5.0] * 6), START, 1.3, 6, 144) is None


def test_trend_alert_reports_the_hour_window():
    first, raised = find_trend_alert(series([10.0] * 144 + [14.0] * 6), START, 1.3, 6, 144)
    assert first == START + STEP * 144 and raised == START + STEP * 149


# ---- rule runs ----
def test_invalid_reading_in_a_run_breaks_it(app, client):
    add_thresholds(); add_asset("A-1", "II")
    values = [7.2, 7.2, None, 7.2, 7.2]                          # the missing reading leaves a gap
    add_readings("S-A-1-VIB", values)
    body = run(client, START, end_of(values)).get_json()
    assert (body["alerts_created"], body["invalid_readings"]) == (0, 1)


def test_class_i_asset_uses_the_lower_limit(app, client):
    add_thresholds(); add_asset("A-1", "I")
    values = [4.6, 4.6, 4.6]                                     # above 4.5 but below 7.1
    add_readings("S-A-1-VIB", values)
    assert run(client, START, end_of(values)).get_json()["alerts_created"] == 1


def test_temperature_limit_is_85_for_every_class(app, client):
    add_thresholds(); add_asset("A-1", "I")
    values = [86, 86, 86]
    add_readings("S-A-1-TMP", values)
    assert run(client, START, end_of(values)).get_json()["alerts_created"] == 1


def test_current_has_no_limit_so_it_never_alerts(app, client):
    add_thresholds(); add_asset("A-1", "II")
    values = [400, 400, 400, 400]
    add_readings("S-A-1-CUR", values)
    assert run(client, START, end_of(values)).get_json()["alerts_created"] == 0


def test_out_of_range_values_are_counted_for_every_indicator(app, client):
    add_thresholds(); add_asset("A-1", "II")
    add_readings("S-A-1-VIB", [101, 3, -0.1])                    # 2 invalid
    add_readings("S-A-1-TMP", [151, -21, 20])                    # 2 invalid
    add_readings("S-A-1-CUR", [501, -1, 100])                    # 2 invalid
    assert run(client, START, START + timedelta(minutes=20)).get_json()["invalid_readings"] == 6


def test_open_threshold_alert_blocks_a_trend_alert(app, client):
    add_thresholds(); add_asset("A-1", "II")
    values = [3.0] * 144 + [8.0] * 6                             # a jump: both rules would fire
    add_readings("S-A-1-VIB", values)
    run(client, START, end_of(values))
    assert [a.alert_type for a in Alert.query.all()] == ["threshold"]


def test_a_new_alert_is_allowed_after_a_false_alarm(app, client):
    add_thresholds(); add_asset("A-1", "II")
    values = [7.2] * 3
    add_readings("S-A-1-VIB", values)
    run(client, START, end_of(values))
    alert_id = Alert.query.one().alert_id
    client.post(f"/api/alerts/{alert_id}/false-alarm", json={"reason": "sensor test"})
    assert run(client, START, end_of(values)).get_json()["alerts_created"] == 1
    assert Alert.query.count() == 2


def test_trend_uses_history_before_the_run_start(app, client):
    add_thresholds(); add_asset("A-1", "II")
    values = [10.0] * 144 + [14.0] * 6
    add_readings("S-A-1-TMP", values)
    only_the_last_hour = START + timedelta(minutes=10 * 144)
    assert run(client, only_the_last_hour, end_of(values)).get_json()["alerts_created"] == 1
