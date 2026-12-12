

from extensions import db


class Reading(db.Model):
    __tablename__ = "reading"

    sensor_id = db.Column(
        db.String(64),
        db.ForeignKey("sensor.sensor_id", onupdate="CASCADE", ondelete="RESTRICT"),
        primary_key=True,
        nullable=False,
    )
    ts = db.Column(db.DateTime, primary_key=True, nullable=False)
    value = db.Column(db.Float, nullable=False)
    valid = db.Column(db.Boolean, nullable=False, default=True)

    sensor = db.relationship("Sensor", backref=db.backref("readings", lazy=True))


class WindowFeature(db.Model):
    __tablename__ = "window_feature"

    asset_id = db.Column(
        db.String(64),
        db.ForeignKey("asset.asset_id", onupdate="CASCADE", ondelete="RESTRICT"),
        primary_key=True,
        nullable=False,
    )
    window_end = db.Column(db.DateTime, primary_key=True, nullable=False)
    vibration_rms = db.Column(db.Float, nullable=True)
    vibration_peak = db.Column(db.Float, nullable=True)
    vibration_kurtosis = db.Column(db.Float, nullable=True)
    temperature_mean = db.Column(db.Float, nullable=True)
    temperature_slope = db.Column(db.Float, nullable=True)
    current_mean = db.Column(db.Float, nullable=True)
    anomaly_score = db.Column(db.Float, nullable=True)

    asset = db.relationship("Asset", backref=db.backref("window_features", lazy=True))
