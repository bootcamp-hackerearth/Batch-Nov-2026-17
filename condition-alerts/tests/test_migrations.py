"""Opt-in migration round trip on the empty dedicated MySQL unit-test schema."""

import os
from pathlib import Path
import pytest
from sqlalchemy import inspect
from app import create_app
from app.models import db
from conftest import checked_url


def test_mysql_migration_round_trip():
    raw = os.getenv("MYSQL_UNIT_TEST_DATABASE_URL")
    if not raw:
        pytest.skip("Set MYSQL_UNIT_TEST_DATABASE_URL for migration test")
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": checked_url(raw, "condition_db_unit_test"),
        }
    )
    with app.app_context():
        assert not inspect(
            db.engine
        ).get_table_names(), "Test migration database must start empty"
    runner = app.test_cli_runner()
    directory = str(Path(__file__).parents[1] / "migrations")

    def command(*args):
        result = runner.invoke(args=["db", *args, "--directory", directory])
        assert result.exit_code == 0, result.output + str(result.exception)

    command("upgrade")
    with app.app_context():
        assert len(set(inspect(db.engine).get_table_names()) - {"alembic_version"}) == 7
        assert any(
            f["referred_table"] == "work_order"
            for f in inspect(db.engine).get_foreign_keys("alert")
        )
    command("downgrade", "0001")
    with app.app_context():
        assert "alert" not in inspect(db.engine).get_table_names()
    # An imported but unversioned reference schema must be validated and adopted.
    command("stamp", "base")
    command("upgrade")
    command("downgrade", "base")
    with app.app_context():
        assert set(inspect(db.engine).get_table_names()) == {"alembic_version"}
        # Only the empty, dedicated test database is affected.
        from sqlalchemy import text

        with db.engine.begin() as conn:
            conn.execute(text("DROP TABLE alembic_version"))
        db.engine.dispose()


def test_sqlite_migration_round_trip(tmp_path):
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path/'migration.db'}",
        }
    )
    runner = app.test_cli_runner()
    directory = str(Path(__file__).parents[1] / "migrations")

    def cmd(*args):
        result = runner.invoke(args=["db", *args, "--directory", directory])
        assert result.exit_code == 0, result.output + str(result.exception)

    cmd("upgrade")
    with app.app_context():
        assert len(set(inspect(db.engine).get_table_names()) - {"alembic_version"}) == 7
    cmd("downgrade", "0001")
    with app.app_context():
        assert "alert" not in inspect(db.engine).get_table_names()
    cmd("upgrade")
    cmd("downgrade", "base")
    with app.app_context():
        assert set(inspect(db.engine).get_table_names()) == {"alembic_version"}
        db.engine.dispose()


@pytest.mark.parametrize(
    "changes, expected",
    [
        (
            ["ALTER TABLE asset RENAME COLUMN name TO old_name"],
            "asset: missing columns name",
        ),
        (
            [
                "DROP TABLE sensor_reading",
                "CREATE TABLE sensor_reading (reading_id INTEGER NOT NULL PRIMARY KEY, "
                "sensor_id VARCHAR(20) NOT NULL REFERENCES sensor(sensor_id), "
                "reading_time DATETIME NOT NULL, value NUMERIC(10, 3))",
            ],
            "sensor_reading: missing unique constraint(s)",
        ),
        (
            [
                "DROP TABLE failure_record",
                "CREATE TABLE failure_record (failure_id INTEGER NOT NULL PRIMARY KEY, "
                "asset_id VARCHAR(20) NOT NULL, failed_at DATETIME NOT NULL, "
                "failure_mode VARCHAR(50))",
            ],
            "failure_record: incompatible foreign keys",
        ),
        (
            [
                "DROP TABLE threshold",
                "CREATE TABLE threshold (indicator VARCHAR(20) NOT NULL, "
                "asset_class VARCHAR(10) NOT NULL, limit_value VARCHAR(10) NOT NULL, "
                "PRIMARY KEY (indicator, asset_class))",
            ],
            "threshold.limit_value: incompatible type",
        ),
    ],
)
def test_migration_refuses_incompatible_existing_schema(
    tmp_path, changes, expected, caplog
):
    """All five table names existing does not prove the schema is compatible."""
    app = create_app(
        {
            "TESTING": True,
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path/'existing.db'}",
        }
    )
    with app.app_context():
        names = ("asset", "sensor", "sensor_reading", "threshold", "failure_record")
        db.metadata.create_all(
            bind=db.engine, tables=[db.metadata.tables[name] for name in names]
        )
        with db.engine.begin() as conn:
            conn.exec_driver_sql(
                "INSERT INTO asset (asset_id, name, asset_class, criticality) "
                "VALUES ('A-TEST', 'Test asset', 'I', 'A')"
            )
            for change in changes:
                conn.exec_driver_sql(change)
    directory = str(Path(__file__).parents[1] / "migrations")
    result = app.test_cli_runner().invoke(
        args=["db", "upgrade", "--directory", directory]
    )
    assert result.exit_code != 0
    assert expected in (result.output + caplog.text + str(result.exception))
    with app.app_context():
        assert "alert" not in inspect(db.engine).get_table_names()
        assert "work_order" not in inspect(db.engine).get_table_names()
        from sqlalchemy import text

        assert db.session.scalar(text("SELECT COUNT(*) FROM asset")) == 1
        db.session.remove()
        db.engine.dispose()
