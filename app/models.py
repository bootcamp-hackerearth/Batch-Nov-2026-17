"""ORM models. They mirror sql/dataset.sql so tests exercise the same constraints as MySQL."""
from sqlalchemy import (BigInteger, CheckConstraint, Column, Computed, DateTime, ForeignKey,
                        ForeignKeyConstraint, Index, Integer, Numeric, String, UniqueConstraint,
                        case)
from sqlalchemy.orm import declarative_base

Base = declarative_base()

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
