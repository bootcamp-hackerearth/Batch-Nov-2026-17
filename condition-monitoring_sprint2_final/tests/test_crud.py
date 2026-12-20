"""Asset CRUD (app/crud.py): create, read, update, delete, and the protection of existing data."""
from datetime import datetime

from app.extensions import db
from app.models import Alert, Asset, FailureRecord, Sensor, SensorReading, Threshold, WorkOrder
from tests.helpers import START, add_asset, add_readings, add_thresholds

NEW = {"asset_id": "A-900", "name": "Demo pump", "asset_class": "II", "criticality": "B", "zone": "Zone 9"}


def create(client, **changes):
    return client.post("/api/assets", json={**NEW, **changes})


def table_counts():
    return tuple(model.query.count() for model in (Asset, Sensor, SensorReading, Threshold, FailureRecord, Alert, WorkOrder))


# ---------------- create ----------------
def test_create_returns_201_and_the_asset(app, client):
    response = create(client)
    assert response.status_code == 201
    assert response.get_json() == {**NEW, "protected": False}
    assert db.session.get(Asset, "A-900").name == "Demo pump"


def test_create_without_zone_and_with_lowercase_values(app, client):
    response = client.post("/api/assets", json={"asset_id": "a-901", "name": " Fan ", "asset_class": "i", "criticality": "c"})
    assert response.status_code == 201
    assert response.get_json() == {"asset_id": "A-901", "name": "Fan", "asset_class": "I", "criticality": "C",
                                   "zone": None, "protected": False}


def test_create_duplicate_is_409_even_in_other_case(app, client):
    create(client)
    assert create(client).status_code == 409
    assert create(client, asset_id="a-900").status_code == 409
    assert Asset.query.count() == 1


def test_create_missing_fields_is_400(app, client):
    response = client.post("/api/assets", json={"asset_id": "A-902"})
    assert response.status_code == 400
    assert "name" in response.get_json()["error"]["message"]


def test_create_invalid_values_are_400(app, client):
    for changes in ({"asset_class": "III"}, {"criticality": "D"}, {"name": ""}, {"name": 5}, {"name": "x" * 101},
                    {"zone": "z" * 21}, {"asset_id": "bad id!"}, {"asset_id": ""}, {"asset_id": "A" * 21},
                    {"asset_id": 7}, {"colour": "red"}):
        assert create(client, **changes).status_code == 400, changes
    assert Asset.query.count() == 0


def test_create_needs_a_json_object(app, client):
    assert client.post("/api/assets").status_code == 400
    assert client.post("/api/assets", json=["A-900"]).status_code == 400


# ---------------- read ----------------
def test_read_returns_the_asset(app, client):
    create(client)
    response = client.get("/api/assets/A-900")
    assert (response.status_code, response.get_json()) == (200, {**NEW, "protected": False})


def test_read_is_case_insensitive(app, client):
    create(client)
    assert client.get("/api/assets/a-900").status_code == 200


def test_read_unknown_asset_is_404(app, client):
    response = client.get("/api/assets/NOPE")
    assert response.status_code == 404
    assert response.get_json()["error"]["code"] == "not_found"


def test_new_asset_shows_in_the_list_as_silent(app, client):
    add_thresholds()
    create(client)
    health = {a["asset_id"]: a["health"] for a in client.get("/api/assets").get_json()}
    assert health == {"A-900": "silent"}                   # no sensors: never shown as healthy (BR-04)


# ---------------- update (PATCH) ----------------
def test_patch_changes_only_the_given_fields(app, client):
    create(client)
    response = client.patch("/api/assets/A-900", json={"name": "Demo pump v2", "criticality": "a"})
    assert response.status_code == 200
    assert response.get_json() == {**NEW, "name": "Demo pump v2", "criticality": "A", "protected": False}
    assert db.session.get(Asset, "A-900").zone == "Zone 9"          # untouched


def test_patch_can_clear_the_zone(app, client):
    create(client)
    assert client.patch("/api/assets/A-900", json={"zone": None}).get_json()["zone"] is None


def test_patch_invalid_input_is_400_and_changes_nothing(app, client):
    create(client)
    for body in ({}, {"criticality": "Z"}, {"asset_class": "X"}, {"name": ""}, {"colour": "red"}, {"asset_id": "A-777"}):
        assert client.patch("/api/assets/A-900", json=body).status_code == 400, body
    assert client.patch("/api/assets/A-900").status_code == 400
    assert db.session.get(Asset, "A-900").name == "Demo pump"


def test_patch_accepts_the_same_asset_id(app, client):
    create(client)
    assert client.patch("/api/assets/A-900", json={"asset_id": "a-900", "name": "New"}).status_code == 200


def test_patch_unknown_asset_is_404(app, client):
    assert client.patch("/api/assets/NOPE", json={"name": "x"}).status_code == 404


# ---------------- delete ----------------
def test_delete_removes_the_asset(app, client):
    create(client)
    assert client.delete("/api/assets/A-900").status_code == 204
    assert client.get("/api/assets/A-900").status_code == 404
    assert Asset.query.count() == 0


def test_delete_unknown_asset_is_404(app, client):
    assert client.delete("/api/assets/NOPE").status_code == 404


def test_full_cycle_leaves_the_other_data_untouched(app, client):
    add_thresholds(); add_asset("A-1", "II", "A")
    add_readings("S-A-1-VIB", [1.0, 2.0, 3.0])
    before = table_counts()
    create(client)
    client.patch("/api/assets/A-900", json={"name": "changed"})
    client.delete("/api/assets/A-900")
    assert table_counts() == before


# ---------------- protection of existing data ----------------
def test_asset_with_sensors_cannot_be_deleted_or_changed(app, client):
    add_thresholds(); add_asset("A-1", "II", "A")
    before = table_counts()
    deleted = client.delete("/api/assets/A-1")
    changed = client.patch("/api/assets/A-1", json={"name": "hacked"})
    assert (deleted.status_code, changed.status_code) == (409, 409)
    assert "3 sensor(s)" in deleted.get_json()["error"]["message"]
    assert db.session.get(Asset, "A-1").name == "Machine A-1"
    assert table_counts() == before
    assert client.get("/api/assets/A-1").get_json()["protected"] is True


def test_asset_with_only_a_failure_record_is_protected(app, client):
    create(client)
    db.session.add(FailureRecord(asset_id="A-900", failed_at=datetime(2026, 6, 1), failure_mode="bearing"))
    db.session.commit()
    assert client.delete("/api/assets/A-900").status_code == 409
    assert client.patch("/api/assets/A-900", json={"name": "x"}).status_code == 409


def test_asset_with_only_an_alert_is_protected(app, client):
    create(client)
    db.session.add(Alert(asset_id="A-900", indicator="vibration_rms", alert_type="threshold",
                         first_reading_time=START, raised_at=START, status="open"))
    db.session.commit()
    assert client.delete("/api/assets/A-900").status_code == 409
    assert Asset.query.count() == 1


def test_asset_becomes_deletable_when_its_data_is_gone(app, client):
    create(client)
    failure = FailureRecord(asset_id="A-900", failed_at=datetime(2026, 6, 1), failure_mode="bearing")
    db.session.add(failure); db.session.commit()
    assert client.delete("/api/assets/A-900").status_code == 409
    db.session.delete(failure); db.session.commit()
    assert client.delete("/api/assets/A-900").status_code == 204
