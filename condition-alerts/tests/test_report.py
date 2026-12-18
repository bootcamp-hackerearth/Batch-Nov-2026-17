from datetime import timedelta
from app.models import db, FailureRecord, Alert
from conftest import BASE
from test_workflow import run


def test_t10_two_failures(client):
    run(client)
    db.session.add(FailureRecord(asset_id="A", failed_at=BASE + timedelta(days=20)))
    db.session.commit()
    result = client.get("/api/report/detection")
    assert result.status_code == 200
    assert (result.json["failures"], result.json["detected"]) == (2, 1)


def test_lookback_boundaries(client):
    # Existing failure is BASE+10 days; one at exactly 14 days prior counts.
    failure = db.session.query(FailureRecord).one()
    db.session.add(
        Alert(
            asset_id="A",
            indicator="current",
            alert_type="trend",
            first_reading_time=failure.failed_at - timedelta(days=14),
            raised_at=failure.failed_at - timedelta(days=14),
            status="open",
        )
    )
    db.session.commit()
    assert client.get("/api/report/detection").json["detected"] == 1
    alert = db.session.query(Alert).one()
    alert.raised_at -= timedelta(seconds=1)
    db.session.commit()
    assert client.get("/api/report/detection").json["detected"] == 0
    alert.raised_at = failure.failed_at
    db.session.commit()
    assert client.get("/api/report/detection").json["detected"] == 0
