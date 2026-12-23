"""Opt-in live MySQL evidence on a disposable copy of the exact official SQL."""

import os
from time import perf_counter
import pytest
from sqlalchemy import inspect, select, func, update, delete
from app import create_app
from app.models import (
    db,
    Asset,
    Sensor,
    SensorReading,
    Threshold,
    FailureRecord,
    Alert,
    WorkOrder,
)
from conftest import checked_url
from test_workflow import run


@pytest.fixture
def official_client():
    raw = os.getenv("MYSQL_TEST_DATABASE_URL")
    if not raw:
        pytest.skip(
            "Set MYSQL_TEST_DATABASE_URL for a dedicated condition_db_test copy"
        )
    url = checked_url(raw, "condition_db_test")
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": url})
    with app.app_context():
        assert {
            "asset",
            "sensor",
            "sensor_reading",
            "threshold",
            "failure_record",
            "alert",
            "work_order",
        } <= set(inspect(db.engine).get_table_names())
        for model, count in [
            (Asset, 6),
            (Sensor, 18),
            (SensorReading, 76245),
            (Threshold, 3),
            (FailureRecord, 5),
        ]:
            assert db.session.scalar(select(func.count()).select_from(model)) == count

        def cleanup():
            db.session.rollback()
            db.session.execute(update(Alert).values(work_order_id=None))
            db.session.execute(delete(WorkOrder))
            db.session.execute(delete(Alert))
            db.session.commit()

        cleanup()
        try:
            yield app.test_client()
        finally:
            cleanup()
            db.session.remove()
            db.engine.dispose()


def verify_official_flow(c, engine_name, enforce_timing):
    start = perf_counter()
    assert run(c).json == {"alerts_created": 3, "invalid_readings": 2}
    elapsed = perf_counter() - start
    print(f"Official {engine_name} rule run: {elapsed:.3f}s (target <10s)")
    if enforce_timing:
        assert elapsed < 10

    def timed_get(path):
        t = perf_counter()
        response = c.get(path)
        elapsed = perf_counter() - t
        print(f"{path}: {elapsed:.3f}s (target <1s)")
        assert response.status_code == 200
        if enforce_timing:
            assert elapsed < 1
        return response.json

    alerts = timed_get("/api/alerts?status=open")
    by_asset = {a["asset_id"]: a for a in alerts}
    assert set(by_asset) == {"A-101", "A-102", "A-201"}
    assert (
        by_asset["A-101"]["alert_type"],
        by_asset["A-101"]["first_reading_time"],
        by_asset["A-101"]["raised_at"],
    ) == ("threshold", "2026-06-12 08:00:00", "2026-06-12 08:20:00")
    assert by_asset["A-102"]["alert_type"] == "trend"
    assert timed_get("/api/report/detection") == {
        "failures": 5,
        "detected": 2,
        "alerts_per_asset_per_week": 0.11898,
    }
    health = {s["sensor_id"]: s for s in timed_get("/api/health/sensors")}
    assert health["S-A202-TMP"]["status"] == "silent"
    assert {a["asset_id"]: a["health"] for a in timed_get("/api/assets")}[
        "A-202"
    ] == "silent"
    assert [
        r["value"]
        for r in timed_get(
            "/api/assets/A-101/readings?indicator=vibration_rms"
            "&from=2026-06-12T08:00:00&to=2026-06-12T08:30:00"
        )
    ] == [7.4, 7.6, 7.8, 7.5]
    aid = by_asset["A-101"]["alert_id"]
    rid = by_asset["A-102"]["alert_id"]
    confirm = c.post(f"/api/alerts/{aid}/confirm")
    assert confirm.status_code == 201 and confirm.json["priority"] == "P1"
    assert c.post(f"/api/alerts/{aid}/confirm").status_code == 409
    assert (
        c.post(f"/api/alerts/{rid}/false-alarm", json={"reason": " "}).status_code
        == 422
    )
    assert (
        c.post(
            f"/api/alerts/{rid}/false-alarm", json={"reason": "Test review"}
        ).status_code
        == 200
    )
    assert run(c).json == {"alerts_created": 0, "invalid_readings": 2}
    assert (
        run(c, start="2026-06-12 08:10:00", end="2026-06-12 08:30:00").json[
            "alerts_created"
        ]
        == 0
    )
    assert db.session.query(WorkOrder).count() == 1


def test_full_mysql_flow_and_timings(official_client):
    verify_official_flow(official_client, "MySQL", True)


def test_official_dataset_sqlite_api():
    """Same official INSERT statements, isolated SQLite schema. Not MySQL proof."""
    import re
    from pathlib import Path

    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})
    with app.app_context():
        db.metadata.create_all(
            bind=db.engine,
            tables=[
                model.__table__
                for model in (Asset, Sensor, SensorReading, Threshold, FailureRecord)
            ],
        )
        try:
            raw = (Path(__file__).parents[1] / "sql/dataset.sql").read_text()
            with db.engine.begin() as conn:
                for statement in re.findall(r"INSERT INTO .*?;", raw, re.DOTALL):
                    # SQLite stores SQLAlchemy DateTime as text including microseconds.
                    # Normalize the test copy only; the original MySQL SQL is unchanged.
                    statement = re.sub(
                        r"'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})'",
                        r"'\1.000000'",
                        statement,
                    )
                    conn.exec_driver_sql(statement)
            # Adopt the populated five-table schema through the real migrations.
            directory = str(Path(__file__).parents[1] / "migrations")
            result = app.test_cli_runner().invoke(
                args=["db", "upgrade", "--directory", directory]
            )
            assert result.exit_code == 0, result.output + str(result.exception)
            for model, count in [
                (Asset, 6),
                (Sensor, 18),
                (SensorReading, 76245),
                (Threshold, 3),
                (FailureRecord, 5),
            ]:
                assert (
                    db.session.scalar(select(func.count()).select_from(model)) == count
                )
            verify_official_flow(app.test_client(), "SQLite", False)
        finally:
            db.session.remove()
            db.engine.dispose()
