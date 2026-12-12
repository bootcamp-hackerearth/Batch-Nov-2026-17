"""Reference SQLAlchemy models for S2-T09.

Adapt the db import to the shared SQLAlchemy extension in your project.
Do not create a second SQLAlchemy() instance.
"""

import uuid
from extensions import db  # Change this import if your project stores db elsewhere.


class Alert(db.Model):
    __tablename__ = "alert"

    alert_id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    asset_id = db.Column(db.String(64), db.ForeignKey("asset.asset_id", onupdate="CASCADE", ondelete="RESTRICT"), nullable=False)
    type = db.Column(db.String(32), nullable=False)
    indicator = db.Column(db.String(64), nullable=False)
    raised_at = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="new")
    work_order_id = db.Column(db.String(64), nullable=True)
    reviewed_by = db.Column(db.String(100), nullable=True)

    __table_args__ = (
        db.CheckConstraint(
            "type IN ('threshold', 'anomaly', 'sensor_silent', 'sensor_stuck')",
            name="chk_alert_type",
        ),
        db.CheckConstraint(
            "status IN ('new', 'confirmed', 'false_alarm', 'auto_closed')",
            name="chk_alert_status",
        ),
    )

    def to_dict(self):
        return {
            "alert_id": self.alert_id,
            "asset_id": self.asset_id,
            "type": self.type,
            "indicator": self.indicator,
            "raised_at": self.raised_at.isoformat() if self.raised_at else None,
            "status": self.status,
            "work_order_id": self.work_order_id,
            "reviewed_by": self.reviewed_by,
        }


class FailureEvent(db.Model):
    __tablename__ = "failure_event"

    failure_id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    asset_id = db.Column(db.String(64), db.ForeignKey("asset.asset_id", onupdate="CASCADE", ondelete="RESTRICT"), nullable=False)
    failed_at = db.Column(db.DateTime, nullable=False)
    failure_mode = db.Column(db.String(32), nullable=False)

    __table_args__ = (
        db.CheckConstraint(
            "failure_mode IN ('bearing', 'imbalance', 'misalignment', 'lubrication', 'other')",
            name="chk_failure_mode",
        ),
    )

    def to_dict(self):
        return {
            "failure_id": self.failure_id,
            "asset_id": self.asset_id,
            "failed_at": self.failed_at.isoformat() if self.failed_at else None,
            "failure_mode": self.failure_mode,
        }
