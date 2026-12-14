"""Simple domain classes used by the condition-monitoring application."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Asset:
    asset_id: str
    name: str
    machine_class: str
    criticality: str
    installed_on: str

    def __str__(self) -> str:
        return f"{self.asset_id} - {self.name} (Class {self.machine_class}, Criticality {self.criticality})"


@dataclass
class Sensor:
    sensor_id: str
    asset_id: str
    indicator: str
    unit: str


@dataclass
class Reading:
    sensor_id: str
    asset_id: str
    indicator: str
    ts: str
    value: float
    valid: bool = True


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


@dataclass
class Alert:
    alert_id: str
    asset_id: str
    alert_type: str
    indicator: str
    raised_at: str
    status: str = "new"
    work_order_id: Optional[str] = None
    reviewed_by: Optional[str] = None

    def __str__(self) -> str:
        return f"{self.alert_id}: {self.alert_type} on {self.asset_id} ({self.status})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Alert):
            return NotImplemented
        return self.alert_id == other.alert_id


@dataclass
class FailureEvent:
    failure_id: str
    asset_id: str
    failed_at: str
    failure_mode: str


@dataclass
class ModelVersion:
    version: str
    trained_on_to: str
    threshold: float
    recall_at_budget: float
    precision_test: float
    median_lead_hours: float
    promoted: bool = False


@dataclass
class WorkOrder:
    work_order_id: str
    alert_id: str
    asset_id: str
    description: str
    created_at: str
    due_by: str
    status: str = "open"

    def __str__(self) -> str:
        return f"{self.work_order_id}: {self.description} (due {self.due_by})"


class MaintenanceWorkOrder(WorkOrder):
    """A corrective maintenance work order."""
    
    def __init__(self, *args, technician_note: str = "Inspect the machine condition.", **kwargs):
        super().__init__(*args, **kwargs)
        self.technician_note = technician_note
