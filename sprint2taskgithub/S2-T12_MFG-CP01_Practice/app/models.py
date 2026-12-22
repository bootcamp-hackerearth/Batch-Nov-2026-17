from datetime import datetime, timezone
from . import db

class Item(db.Model):
    __tablename__ = "item"
    item_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    lot_size_rule = db.Column(db.String(30), nullable=False)
    lead_time = db.Column(db.Integer, nullable=False)

class ExceptionRecord(db.Model):
    # Generic practice schema; confirm exact MFG-CP-01 schema before submission.
    __tablename__ = "exception"
    exception_id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey("item.item_id"), nullable=False)
    exception_type = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(20), nullable=False, default="OPEN")
    created_at = db.Column(db.DateTime(timezone=True), nullable=False,
                           default=lambda: datetime.now(timezone.utc))
