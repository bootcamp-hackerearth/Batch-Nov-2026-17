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
