"""Typed domain objects corresponding to the TDD data model."""
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional

@dataclass
class Asset:
    asset_id: str
    name: str
    asset_class: str       # I or II (ISO 10816 machine class)
    criticality: str        # A, B or C
    installed_on: str

    def to_dict(self): return asdict(self)

@dataclass
class Sensor:
    sensor_id: str
    asset_id: str
    indicator: str          # vibration_rms, temperature, current
    unit: str

    def to_dict(self): return asdict(self)

@dataclass
class Reading:
    sensor_id: str
    ts: str
    value: float
    valid: bool = True

    def to_dict(self): return asdict(self)

@dataclass
class WindowFeature:
    asset_id: str
    window_end: str
    vibration_rms: float
    vibration_peak: float
    vibration_kurtosis: float
    temperature_mean: float
    temperature_slope: float
    current_mean: float
    anomaly_score: float = 0.0

    def to_dict(self): return asdict(self)

@dataclass
class Alert:
    alert_id: str
    asset_id: str
    type: str
    indicator: str
    raised_at: str
    status: str = "new"
    work_order_id: Optional[str] = None
    reviewed_by: Optional[str] = None

    def to_dict(self): return asdict(self)

@dataclass
class FailureEvent:
    failure_id: str
    asset_id: str
    failed_at: str
    failure_mode: str

    def to_dict(self): return asdict(self)

@dataclass
class ModelVersion:
    version: str
    trained_on_to: str
    threshold: float
    recall_at_budget: float
    precision_test: float
    median_lead_hours: float
    promoted: bool = False

    def to_dict(self): return asdict(self)

@dataclass
class WorkOrder:
    work_order_id: str
    alert_id: str
    asset_id: str
    priority: str
    created_at: str
    due_by: str
    status: str = "open"
    technician_note: str = ""

    def to_dict(self): return asdict(self)
