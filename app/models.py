"""ORM models. They mirror sql/dataset.sql so tests exercise the same constraints as MySQL."""
from sqlalchemy import (BigInteger, CheckConstraint, Column, Computed, DateTime, ForeignKey,
                        ForeignKeyConstraint, Index, Integer, Numeric, String, UniqueConstraint,
                        case)
from sqlalchemy.orm import declarative_base

Base = declarative_base()

# Same rule as the SQL: IF(status = 'open', CONCAT(asset_id, '|', indicator), NULL).
# `.concat()` renders as CONCAT() on MySQL and as || on SQLite.
_OPEN_KEY = case(
    (Column("status", String).op("=")("open"),
     Column("asset_id", String).concat("|").concat(Column("indicator", String))),
    else_=None)


class Asset(Base):
    __tablename__ = "asset"
    asset_id = Column(String(20), primary_key=True)
    name = Column(String(100), nullable=False)
    asset_class = Column(String(10), nullable=False)
    criticality = Column(String(1), nullable=False)
    zone = Column(String(20))


class Sensor(Base):
    __tablename__ = "sensor"
    sensor_id = Column(String(20), primary_key=True)
    asset_id = Column(String(20), ForeignKey("asset.asset_id"), nullable=False)
    indicator = Column(String(20), nullable=False)
    unit = Column(String(10), nullable=False)


class Reading(Base):
    __tablename__ = "sensor_reading"
    reading_id = Column(BigInteger().with_variant(Integer, "sqlite"), primary_key=True, autoincrement=True)
    sensor_id = Column(String(20), ForeignKey("sensor.sensor_id"), nullable=False)
    reading_time = Column(DateTime, nullable=False)
    value = Column(Numeric(10, 3))
    __table_args__ = (UniqueConstraint("sensor_id", "reading_time", name="uq_sensor_time"),)


class Threshold(Base):
    __tablename__ = "threshold"
    indicator = Column(String(20), primary_key=True)
    asset_class = Column(String(10), primary_key=True)
    limit_value = Column(Numeric(10, 3), nullable=False)


class Failure(Base):
    __tablename__ = "failure_record"
    failure_id = Column(Integer, primary_key=True)
    asset_id = Column(String(20), ForeignKey("asset.asset_id"), nullable=False)
    failed_at = Column(DateTime, nullable=False)
    failure_mode = Column(String(50))


class Alert(Base):
    __tablename__ = "alert"
    alert_id = Column(Integer, primary_key=True)
    asset_id = Column(String(20), ForeignKey("asset.asset_id", name="fk_alert_asset"), nullable=False)
    indicator = Column(String(20), nullable=False)
    alert_type = Column(String(10), nullable=False)
    first_reading_time = Column(DateTime, nullable=False)
    last_reading_time = Column(DateTime, nullable=False)
    raised_at = Column(DateTime, nullable=False)
    status = Column(String(15), nullable=False, default="open", server_default="open")
    false_alarm_reason = Column(String(200))
    # alert and work_order point at each other; the SQL adds this key afterwards with ALTER TABLE.
    work_order_id = Column(Integer, ForeignKey("work_order.work_order_id", name="fk_alert_work_order",
                                               use_alter=True))
    # One open alert per asset and indicator: NULL (so unconstrained) once the alert is reviewed.
    open_key = Column(String(45), Computed(_OPEN_KEY, persisted=True))
    __table_args__ = (
        UniqueConstraint("open_key", name="uq_open_alert"),
        Index("ix_alert_asset_time", "asset_id", "raised_at"),
        CheckConstraint("alert_type IN ('threshold', 'trend')", name="ck_alert_type"),
        CheckConstraint("status IN ('open', 'confirmed', 'false_alarm')", name="ck_alert_status"),
    )


class WorkOrder(Base):
    __tablename__ = "work_order"
    work_order_id = Column(Integer, primary_key=True)
    alert_id = Column(Integer, ForeignKey("alert.alert_id", name="fk_wo_alert"), unique=True, nullable=False)
    asset_id = Column(String(20), ForeignKey("asset.asset_id", name="fk_wo_asset"), nullable=False)
    priority = Column(String(2), nullable=False)
    created_at = Column(DateTime, nullable=False)
    due_by = Column(DateTime, nullable=False)
    status = Column(String(15), nullable=False, default="open", server_default="open")
    __table_args__ = (
        CheckConstraint("priority IN ('P1', 'P2', 'P3')", name="ck_wo_priority"),
        CheckConstraint("status IN ('open', 'closed')", name="ck_wo_status"),
    )
