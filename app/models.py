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
