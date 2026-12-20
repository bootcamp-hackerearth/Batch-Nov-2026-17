"""SQLAlchemy models matching the seven tables in the revised MFG-CP-05 design."""
from datetime import datetime
from .extensions import db


class Asset(db.Model):
    __tablename__ = "asset"
    asset_id = db.Column(db.String(20), primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    asset_class = db.Column(db.String(10), nullable=False)
    criticality = db.Column(db.String(1), nullable=False)
    zone = db.Column(db.String(20))
    sensors = db.relationship("Sensor", backref="asset", lazy=True)
    failures = db.relationship("FailureRecord", backref="asset", lazy=True)
    alerts = db.relationship("Alert", backref="asset", lazy=True)
    work_orders = db.relationship("WorkOrder", backref="asset", lazy=True)


class Sensor(db.Model):
    __tablename__ = "sensor"
    sensor_id = db.Column(db.String(20), primary_key=True)
    asset_id = db.Column(db.String(20), db.ForeignKey("asset.asset_id"), nullable=False, index=True)
    indicator = db.Column(db.String(20), nullable=False)
    unit = db.Column(db.String(10), nullable=False)
    readings = db.relationship("SensorReading", backref="sensor", lazy=True)


class SensorReading(db.Model):
    __tablename__ = "sensor_reading"
    reading_id = db.Column(db.BigInteger().with_variant(db.Integer, "sqlite"), primary_key=True, autoincrement=True)
    sensor_id = db.Column(db.String(20), db.ForeignKey("sensor.sensor_id"), nullable=False, index=True)
    reading_time = db.Column(db.DateTime, nullable=False, index=True)
    value = db.Column(db.Numeric(10, 3))
    __table_args__ = (db.UniqueConstraint("sensor_id", "reading_time", name="uq_sensor_time"),)


class Threshold(db.Model):
    __tablename__ = "threshold"
    indicator = db.Column(db.String(20), primary_key=True)
    asset_class = db.Column(db.String(10), primary_key=True)
    limit_value = db.Column(db.Numeric(10, 3), nullable=False)


class FailureRecord(db.Model):
    __tablename__ = "failure_record"
    failure_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    asset_id = db.Column(db.String(20), db.ForeignKey("asset.asset_id"), nullable=False, index=True)
    failed_at = db.Column(db.DateTime, nullable=False, index=True)
    failure_mode = db.Column(db.String(50))


class Alert(db.Model):
    __tablename__ = "alert"
    alert_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    asset_id = db.Column(db.String(20), db.ForeignKey("asset.asset_id"), nullable=False, index=True)
    indicator = db.Column(db.String(20), nullable=False)
    alert_type = db.Column(db.String(10), nullable=False)  # threshold or trend
    first_reading_time = db.Column(db.DateTime, nullable=False)
    raised_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, index=True)
    status = db.Column(db.String(15), nullable=False, default="open", index=True)
    false_alarm_reason = db.Column(db.String(200))
    # TDD keeps the reverse work-order reference on alert; WorkOrder.alert_id is also
    # UNIQUE so a second work order for the same alert is impossible.
    work_order_id = db.Column(
        db.Integer, db.ForeignKey("work_order.work_order_id", use_alter=True,
                                   name="fk_alert_work_order_id"), unique=True
    )
    __table_args__ = (
        db.Index("ix_alert_open_asset_indicator", "asset_id", "indicator", "status"),
    )


class WorkOrder(db.Model):
    __tablename__ = "work_order"
    work_order_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    alert_id = db.Column(db.Integer, db.ForeignKey("alert.alert_id"), nullable=False, unique=True)
    asset_id = db.Column(db.String(20), db.ForeignKey("asset.asset_id"), nullable=False)
    priority = db.Column(db.String(2), nullable=False)  # P1, P2 or P3
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    due_by = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(15), nullable=False, default="open")
    alert = db.relationship("Alert", foreign_keys=[alert_id], uselist=False)
