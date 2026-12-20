"""The 7 tables. The first five are provided with the project (they mirror
sql/dataset.sql exactly); `alert` and `work_order` are created by the migration."""
from sqlalchemy import CheckConstraint, UniqueConstraint

from app.extensions import db

# BIGINT in MySQL; SQLite (used only in unit tests) needs INTEGER for auto-increment
BigId = db.BigInteger().with_variant(db.Integer, "sqlite")


# ---------------- provided tables ----------------
class Asset(db.Model):
    __tablename__ = "asset"
    asset_id = db.Column(db.String(20), primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    asset_class = db.Column(db.String(10), nullable=False)          # I or II
    criticality = db.Column(db.CHAR(1), nullable=False)             # A, B or C
    zone = db.Column(db.String(20))


class Sensor(db.Model):
    __tablename__ = "sensor"
    sensor_id = db.Column(db.String(20), primary_key=True)
    asset_id = db.Column(db.String(20), db.ForeignKey("asset.asset_id"), nullable=False)
    indicator = db.Column(db.String(20), nullable=False)            # vibration_rms, temperature, current
    unit = db.Column(db.String(10), nullable=False)


class SensorReading(db.Model):
    __tablename__ = "sensor_reading"
    reading_id = db.Column(BigId, primary_key=True, autoincrement=True)
    sensor_id = db.Column(db.String(20), db.ForeignKey("sensor.sensor_id"), nullable=False)
    reading_time = db.Column(db.DateTime, nullable=False)           # UTC, 10-minute steps
    value = db.Column(db.Numeric(10, 3))                            # may be NULL in the provided data
    __table_args__ = (UniqueConstraint("sensor_id", "reading_time", name="uq_sensor_time"),)


class Threshold(db.Model):
    __tablename__ = "threshold"
    indicator = db.Column(db.String(20), primary_key=True)
    asset_class = db.Column(db.String(10), primary_key=True)        # I, II or all
    limit_value = db.Column(db.Numeric(10, 3), nullable=False)


class FailureRecord(db.Model):
    __tablename__ = "failure_record"
    failure_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    asset_id = db.Column(db.String(20), db.ForeignKey("asset.asset_id"), nullable=False)
    failed_at = db.Column(db.DateTime, nullable=False)
    failure_mode = db.Column(db.String(50))


# ---------------- tables created by the application ----------------
class Alert(db.Model):
    __tablename__ = "alert"
    alert_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    asset_id = db.Column(db.String(20), db.ForeignKey("asset.asset_id"), nullable=False)
    indicator = db.Column(db.String(20), nullable=False)
    alert_type = db.Column(db.String(10), nullable=False)           # threshold or trend
    first_reading_time = db.Column(db.DateTime, nullable=False)
    raised_at = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(15), nullable=False, default="open", server_default="open")
    false_alarm_reason = db.Column(db.String(200))
    # use_alter: alert and work_order point at each other, so this key is added last
    work_order_id = db.Column(db.Integer, db.ForeignKey("work_order.work_order_id",
                                                        use_alter=True, name="fk_alert_work_order"))
    __table_args__ = (
        CheckConstraint("alert_type IN ('threshold', 'trend')", name="ck_alert_type"),
        CheckConstraint("status IN ('open', 'confirmed', 'false_alarm')", name="ck_alert_status"),
    )

    def to_dict(self):
        return {
            "alert_id": self.alert_id,
            "asset_id": self.asset_id,
            "indicator": self.indicator,
            "alert_type": self.alert_type,
            "first_reading_time": self.first_reading_time.isoformat(),
            "raised_at": self.raised_at.isoformat(),
            "status": self.status,
            "false_alarm_reason": self.false_alarm_reason,
            "work_order_id": self.work_order_id,
        }


class WorkOrder(db.Model):
    __tablename__ = "work_order"
    work_order_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    alert_id = db.Column(db.Integer, db.ForeignKey("alert.alert_id"), nullable=False, unique=True)
    asset_id = db.Column(db.String(20), db.ForeignKey("asset.asset_id"), nullable=False)
    priority = db.Column(db.CHAR(2), nullable=False)                # P1 to P3
    created_at = db.Column(db.DateTime, nullable=False)
    due_by = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(15), nullable=False, default="open", server_default="open")
    __table_args__ = (
        CheckConstraint("priority IN ('P1', 'P2', 'P3')", name="ck_work_order_priority"),
        CheckConstraint("status IN ('open', 'closed')", name="ck_work_order_status"),
    )
