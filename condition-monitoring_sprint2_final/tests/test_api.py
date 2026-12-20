"""Every endpoint: success and each error code of TDD section 14."""
from datetime import datetime

from app.extensions import db
from app.models import Alert, WorkOrder
from tests.helpers import START, add_asset, add_readings, add_thresholds


def make_alert(asset_id="A-1", status="open"):
    alert = Alert(asset_id=asset_id, indicator="vibration_rms", alert_type="threshold",
                  first_reading_time=START, raised_at=START, status=status)
    db.session.add(alert)
    db.session.commit()
    return alert.alert_id


# ---------- POST /api/rules/run ----------
def test_rules_run_success_shape(app, client):
    add_thresholds(); add_asset()
    body = client.post("/api/rules/run", json={"from": "2026-06-01T00:00:00", "to": "2026-06-02T00:00:00"})
    assert body.status_code == 200
    assert set(body.get_json()) == {"alerts_created", "invalid_readings"}


def test_rules_run_reversed_range_is_422(app, client):
    response = client.post("/api/rules/run", json={"from": "2026-06-02T00:00:00", "to": "2026-06-01T00:00:00"})
    assert response.status_code == 422
    assert response.get_json()["error"]["code"] == "unprocessable"


def test_rules_run_bad_input_is_400(app, client):
    assert client.post("/api/rules/run").status_code == 400                                   # no body
    assert client.post("/api/rules/run", json={"from": "2026-06-01T00:00:00"}).status_code == 400
    assert client.post("/api/rules/run", json={"from": "yesterday", "to": "today"}).status_code == 400
    assert client.post("/api/rules/run", json=["a"]).status_code == 400


def test_rules_run_accepts_a_space_and_a_time_zone(app, client):
    assert client.post("/api/rules/run", json={"from": "2026-06-01 00:00:00", "to": "2026-06-02T05:30:00+05:30"}).status_code == 200


# ---------- GET /api/assets ----------
def test_assets_list_health_ok_watch_silent(app, client):
    add_thresholds()
    for asset_id in ("A-1", "A-2", "A-3"):
        add_asset(asset_id)
    app.config["AS_OF_TIME"] = datetime(2026, 6, 30, 10, 0)
    for asset_id in ("A-1", "A-2"):                                    # A-3 sends nothing: silent
        for kind in ("VIB", "TMP", "CUR"):
            add_readings(f"S-{asset_id}-{kind}", [1.0], start=datetime(2026, 6, 30, 9, 50))
    make_alert("A-2")                                                  # an open alert: watch
    health = {a["asset_id"]: a["health"] for a in client.get("/api/assets").get_json()}
    assert health == {"A-1": "ok", "A-2": "watch", "A-3": "silent"}


def test_silent_takes_priority_over_watch(app, client):
    add_thresholds(); add_asset("A-1")
    app.config["AS_OF_TIME"] = datetime(2026, 6, 30, 10, 0)
    make_alert("A-1")
    assert client.get("/api/assets").get_json()[0]["health"] == "silent"


# ---------- GET /api/assets/{id}/readings ----------
def test_readings_success_and_time_window(app, client):
    add_thresholds(); add_asset()
    add_readings("S-A-1-VIB", [1.0, 2.0, 3.0, 4.0])
    url = "/api/assets/A-1/readings?indicator=vibration_rms&from=2026-06-01T00:10:00&to=2026-06-01T00:20:00"
    assert [r["value"] for r in client.get(url).get_json()] == [2.0, 3.0]


def test_readings_unknown_asset_is_404(app, client):
    assert client.get("/api/assets/NOPE/readings?indicator=current").status_code == 404


def test_readings_bad_indicator_or_dates_are_400(app, client):
    add_asset()
    assert client.get("/api/assets/A-1/readings").status_code == 400
    assert client.get("/api/assets/A-1/readings?indicator=pressure").status_code == 400
    assert client.get("/api/assets/A-1/readings?indicator=current&from=soon").status_code == 400
    assert client.get("/api/assets/A-1/readings?indicator=current&from=2026-06-02T00:00:00&to=2026-06-01T00:00:00").status_code == 400


# ---------- GET /api/alerts ----------
def test_alerts_list_and_filter(app, client):
    add_asset()
    make_alert(status="open"); make_alert(status="confirmed")
    assert len(client.get("/api/alerts").get_json()) == 2
    only_open = client.get("/api/alerts?status=open").get_json()
    assert [a["status"] for a in only_open] == ["open"]
    assert set(only_open[0]) == {"alert_id", "asset_id", "indicator", "alert_type", "first_reading_time",
                                 "raised_at", "status", "false_alarm_reason", "work_order_id"}


def test_alerts_unknown_status_is_400(app, client):
    assert client.get("/api/alerts?status=bogus").status_code == 400


# ---------- POST /api/alerts/{id}/confirm ----------
def test_confirm_success_updates_the_alert(app, client):
    add_asset("A-1", "II", "B")
    alert_id = make_alert()
    response = client.post(f"/api/alerts/{alert_id}/confirm")
    body = response.get_json()
    assert response.status_code == 201 and body["priority"] == "P2"
    alert = client.get("/api/alerts?status=confirmed").get_json()[0]
    assert alert["work_order_id"] == body["work_order_id"]


def test_confirm_unknown_alert_is_404(app, client):
    assert client.post("/api/alerts/999/confirm").status_code == 404


def test_confirm_a_false_alarm_is_409(app, client):
    add_asset()
    alert_id = make_alert(status="false_alarm")
    assert client.post(f"/api/alerts/{alert_id}/confirm").status_code == 409
    assert WorkOrder.query.count() == 0


# ---------- POST /api/alerts/{id}/false-alarm ----------
def test_false_alarm_success_stores_the_reason(app, client):
    add_asset()
    alert_id = make_alert()
    response = client.post(f"/api/alerts/{alert_id}/false-alarm", json={"reason": "  maintenance test run  "})
    assert (response.status_code, response.get_json()) == (200, {"status": "false_alarm"})
    assert client.get("/api/alerts?status=false_alarm").get_json()[0]["false_alarm_reason"] == "maintenance test run"


def test_false_alarm_empty_reason_is_422(app, client):
    add_asset()
    alert_id = make_alert()
    for body in ({"reason": ""}, {"reason": "   "}, {}, None):
        assert client.post(f"/api/alerts/{alert_id}/false-alarm", json=body).status_code == 422
    assert client.get("/api/alerts?status=open").get_json()                  # still open


def test_false_alarm_on_a_closed_alert_is_409(app, client):
    add_asset()
    alert_id = make_alert(status="confirmed")
    assert client.post(f"/api/alerts/{alert_id}/false-alarm", json={"reason": "x"}).status_code == 409


def test_false_alarm_unknown_alert_is_404(app, client):
    assert client.post("/api/alerts/999/false-alarm", json={"reason": "x"}).status_code == 404


# ---------- GET /api/health/sensors and /api/report/detection ----------
def test_health_sensors_shape(app, client):
    add_asset()
    body = client.get("/api/health/sensors").get_json()
    assert len(body) == 3 and set(body[0]) == {"sensor_id", "last_reading_time", "status"}


def test_a_null_latest_reading_does_not_count_as_alive(app, client):
    add_asset()
    app.config["AS_OF_TIME"] = datetime(2026, 6, 30, 10, 0)
    add_readings("S-A-1-VIB", [3.0], start=datetime(2026, 6, 30, 8, 0))
    add_readings("S-A-1-VIB", [None], start=datetime(2026, 6, 30, 9, 50))   # newest reading is NULL
    sensor = next(s for s in client.get("/api/health/sensors").get_json() if s["sensor_id"] == "S-A-1-VIB")
    assert sensor["status"] == "silent" and sensor["last_reading_time"].startswith("2026-06-30T08:00")


def test_report_with_no_data(app, client):
    assert client.get("/api/report/detection").get_json() == {"failures": 0, "detected": 0, "alerts_per_asset_per_week": 0}


# ---------- errors in general ----------
def test_unknown_url_and_wrong_method_are_json(app, client):
    assert client.get("/api/nothing").get_json()["error"]["code"] == "not_found"
    assert client.get("/api/rules/run").status_code == 405
