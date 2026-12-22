"""S2-T03 reference for the existing api_models.py.

Your uploaded MFG-CP-05 project ALREADY defines Asset and Sensor in api_models.py.
Do not replace the full api_models.py with this file. Keep the existing project
models and compare these two class definitions with them.
"""
from extensions import db


class Asset(db.Model):
    __tablename__ = "asset"

    asset_id = db.Column(db.String(40), primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    machine_class = db.Column("class", db.String(2), nullable=False)
    criticality = db.Column(db.String(1), nullable=False)
    installed_on = db.Column(db.Date, nullable=True)

    sensors = db.relationship(
        "Sensor",
        back_populates="asset",
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        db.CheckConstraint("`class` IN ('I','II')", name="ck_asset_class"),
        db.CheckConstraint(
            "criticality IN ('A','B','C')",
            name="ck_asset_criticality",
        ),
    )


class Sensor(db.Model):
    __tablename__ = "sensor"

    sensor_id = db.Column(db.String(40), primary_key=True)
    asset_id = db.Column(
        db.String(40),
        db.ForeignKey("asset.asset_id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    indicator = db.Column(db.String(30), nullable=False)
    unit = db.Column(db.String(20), nullable=False)

    asset = db.relationship("Asset", back_populates="sensors")

    __table_args__ = (
        db.CheckConstraint(
            "indicator IN ('vibration_rms','temperature','current')",
            name="ck_sensor_indicator",
        ),
    )
