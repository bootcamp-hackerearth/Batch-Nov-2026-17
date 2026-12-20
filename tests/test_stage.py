"""Reconstruction-only checks for database-independent logic."""
from datetime import datetime, timedelta

from app.data import is_valid
from app.rules import threshold_events, trend_events
from app.alerts import PRIORITY


def test_core_validation_and_rules():
    t = datetime(2026, 6, 10, 8)
    rows = [(t + timedelta(minutes=10*i), v) for i, v in enumerate([7.2, 7.2, 7.2])]
    assert list(threshold_events(rows, 7.1)) == [("threshold", t, t + timedelta(minutes=20))]
    assert list(threshold_events(rows[:2], 7.1)) == []
    assert list(threshold_events([rows[0], rows[2]], 7.1)) == []
    series = [(t + timedelta(minutes=10*i), v) for i, v in enumerate([2.5]*144 + [3.5]*6)]
    assert len(list(trend_events(series))) == 1
    assert is_valid("temperature", 85)
    assert not is_valid("vibration_rms", -1)
    assert not is_valid("current", None)
    assert PRIORITY == {"A": ("P1", 24), "B": ("P2", 72), "C": ("P3", 168)}

TABLES = ['asset', 'sensor', 'sensor_reading', 'threshold', 'failure_record', 'alert', 'work_order']
FK_PAIRS = [('sensor', 'asset'), ('sensor_reading', 'sensor'), ('failure_record', 'asset'), ('alert', 'asset'), ('alert', 'work_order'), ('work_order', 'alert'), ('work_order', 'asset')]


def test_stage_schema():
    from app import create_app
    from app.models import Base
    from sqlalchemy import inspect
    app = create_app("sqlite://")
    Base.metadata.create_all(app.engine)
    inspector = inspect(app.engine)
    assert sorted(inspector.get_table_names()) == sorted(TABLES)
    for name in TABLES:
        assert inspector.get_pk_constraint(name)["constrained_columns"]
    for name, target in FK_PAIRS:
        assert target in {fk["referred_table"] for fk in inspector.get_foreign_keys(name)}


def test_stage_seed_data():
    import re
    from pathlib import Path
    from app import create_app
    from app.models import Base
    from sqlalchemy import text
    app = create_app("sqlite://")
    Base.metadata.create_all(app.engine)
    sql = Path("sql/dataset.sql").read_text()
    inserts = re.findall(r"(?ms)^INSERT INTO .*?;", sql)
    with app.engine.begin() as connection:
        for statement in inserts:
            connection.exec_driver_sql(statement)
        for table, count in EXPECTED_COUNTS.items():
            assert connection.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar_one() == count
        assert connection.exec_driver_sql("PRAGMA foreign_key_check").all() == []

EXPECTED_COUNTS = {'asset': 6, 'sensor': 18, 'threshold': 3, 'failure_record': 5, 'sensor_reading': 76245}
