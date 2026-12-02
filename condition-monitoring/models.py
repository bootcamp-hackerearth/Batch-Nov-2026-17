from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class Asset:
    asset_id: str
    name: str
    asset_class: str
    criticality: str
    installed_on: Optional[str] = None


@dataclass
class Sensor:
    sensor_id: str
    asset_id: str
    indicator: str
    unit: str

@dataclass
class Reading:
    sensor_id: str
    ts: datetime
    value: float
    valid: bool = True


@dataclass
class WindowFeature:
    asset_id: str
    window_end: datetime
    vibration_rms: Optional[float] = None
    vibration_peak: Optional[float] = None
    vibration_kurtosis: Optional[float] = None
    temperature_mean: Optional[float] = None
    temperature_slope: Optional[float] = None
    current_mean: Optional[float] = None
    anomaly_score: Optional[float] = None

@dataclass
class Alert:
    alert_id: str
    asset_id: str
    alert_type: str
    indicator: str
    raised_at: datetime
    status: str
    work_order_id: Optional[str] = None
    reviewed_by: Optional[str] = None


@dataclass
class FailureEvent:
    failure_id: str
    asset_id: str
    failed_at: datetime
    failure_mode: str

@dataclass
class ModelVersion:
    version: str
    trained_on_to: datetime
    threshold: float
    recall_at_budget: float
    precision_test: float
    median_lead_hours: float
    promoted: bool = False