from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import BigInteger, Integer, event
from sqlalchemy.engine import Engine


@event.listens_for(Engine, "connect")
def enable_sqlite_foreign_keys(connection, _record) -> None:
    """Enforce foreign keys in SQLite tests as well as in MySQL."""
    if connection.__class__.__module__.startswith("sqlite3"):
        connection.execute("PRAGMA foreign_keys=ON")


db = SQLAlchemy()


class Asset(db.Model):
    """Equipment monitored by the system."""

    __tablename__ = "asset"
    asset_id = db.Column(db.String(20), primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    asset_class = db.Column(db.String(10), nullable=False)
    criticality = db.Column(db.CHAR(1), nullable=False)
    zone = db.Column(db.String(20))


class Sensor(db.Model):
    """Sensor belonging to an asset."""

    __tablename__ = "sensor"
    sensor_id = db.Column(db.String(20), primary_key=True)
    asset_id = db.Column(db.String(20), db.ForeignKey("asset.asset_id"), nullable=False)
    indicator = db.Column(db.String(20), nullable=False)
    unit = db.Column(db.String(10), nullable=False)
    asset = db.relationship(Asset)


class SensorReading(db.Model):
    """Stored reading with a unique sensor and timestamp."""

    __tablename__ = "sensor_reading"
    reading_id = db.Column(
        BigInteger().with_variant(Integer, "sqlite"),
        primary_key=True,
        autoincrement=True,
    )
    sensor_id = db.Column(
        db.String(20), db.ForeignKey("sensor.sensor_id"), nullable=False
    )
    reading_time = db.Column(db.DateTime, nullable=False)
    value = db.Column(db.Numeric(10, 3))
    sensor = db.relationship(Sensor)
    __table_args__ = (
        db.UniqueConstraint("sensor_id", "reading_time", name="uq_sensor_time"),
    )


class Threshold(db.Model):
    """Approved limit for an indicator and asset class."""

    __tablename__ = "threshold"
    indicator = db.Column(db.String(20), primary_key=True)
    asset_class = db.Column(db.String(10), primary_key=True)
    limit_value = db.Column(db.Numeric(10, 3), nullable=False)


class FailureRecord(db.Model):
    """Historical equipment failure."""

    __tablename__ = "failure_record"
    failure_id = db.Column(db.Integer, primary_key=True)
    asset_id = db.Column(db.String(20), db.ForeignKey("asset.asset_id"), nullable=False)
    failed_at = db.Column(db.DateTime, nullable=False)
    failure_mode = db.Column(db.String(50))
    asset = db.relationship(Asset)


class Alert(db.Model):
    """Detected condition and its review status."""

    __tablename__ = "alert"
    alert_id = db.Column(db.Integer, primary_key=True)
    asset_id = db.Column(db.String(20), db.ForeignKey("asset.asset_id"), nullable=False)
    indicator = db.Column(db.String(20), nullable=False)
    alert_type = db.Column(db.String(10), nullable=False)
    first_reading_time = db.Column(db.DateTime, nullable=False)
    raised_at = db.Column(db.DateTime, nullable=False)
    status = db.Column(
        db.String(15), nullable=False, default="open", server_default="open"
    )
    false_alarm_reason = db.Column(db.String(200))
    work_order_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "work_order.work_order_id", name="fk_alert_work_order", use_alter=True
        ),
    )
    asset = db.relationship(Asset)
    __table_args__ = (
        db.Index("ix_alert_asset_indicator_status", "asset_id", "indicator", "status"),
        db.Index("ix_alert_asset_raised", "asset_id", "raised_at"),
        db.CheckConstraint("alert_type IN ('threshold','trend')", name="ck_alert_type"),
        db.CheckConstraint(
            "status IN ('open','confirmed','false_alarm')", name="ck_alert_status"
        ),
    )


class WorkOrder(db.Model):
    """Maintenance order created from a confirmed alert."""

    __tablename__ = "work_order"
    __table_args__ = (
        db.CheckConstraint(
            "priority IN ('P1','P2','P3')", name="ck_work_order_priority"
        ),
        db.CheckConstraint("status IN ('open','closed')", name="ck_work_order_status"),
    )
    work_order_id = db.Column(db.Integer, primary_key=True)
    alert_id = db.Column(
        db.Integer, db.ForeignKey("alert.alert_id"), nullable=False, unique=True
    )
    asset_id = db.Column(db.String(20), db.ForeignKey("asset.asset_id"), nullable=False)
    priority = db.Column(db.CHAR(2), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False)
    due_by = db.Column(db.DateTime, nullable=False)
    status = db.Column(
        db.String(15), nullable=False, default="open", server_default="open"
    )
    alert = db.relationship(Alert, foreign_keys=[alert_id])
    asset = db.relationship(Asset)
