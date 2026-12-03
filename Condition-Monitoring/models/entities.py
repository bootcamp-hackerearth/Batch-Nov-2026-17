"""Domain entities for assets, sensors, readings, alerts and work orders."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from models.base import Identified

@dataclass
class Asset(Identified):
    asset_id: str
    name: str
    machine_class: str = "II"
    criticality: str = "B"

    def __post_init__(self) -> None:
        Identified.__init__(self, self.asset_id)
        self.machine_class = self.machine_class.upper()
        self.criticality = self.criticality.upper()

    def summary(self) -> str:
        return f"{self.asset_id} - {self.name} (Class {self.machine_class}, Priority {self.criticality})"

@dataclass
class Sensor(Identified):
    sensor_id: str
    asset_id: str
    indicator: str
    last_value: Optional[float] = None

    def __post_init__(self) -> None:
        Identified.__init__(self, self.sensor_id)

    def summary(self) -> str:
        return f"{self.sensor_id} - {self.indicator} on {self.asset_id}"

@dataclass(frozen=True)
class Reading:
    sensor_id: str
    value: float
    timestamp: datetime
    valid: bool = True

@dataclass(frozen=True)
class WindowFeature:
    asset_id: str
    indicator: str
    mean: Optional[float]
    peak: Optional[float]
    count: int
    window_start: datetime
    window_end: datetime

@dataclass
class Alert(Identified):
    alert_id: str
    asset_id: str
    indicator: str
    message: str
    status: str = "new"
    created_at: datetime = field(default_factory=datetime.now)
    false_alarm_reason: Optional[str] = None

    def __post_init__(self) -> None:
        Identified.__init__(self, self.alert_id)

    def summary(self) -> str:
        return f"{self.alert_id} | {self.asset_id} | {self.status} | {self.message}"

@dataclass
class FailureEvent(Identified):
    failure_id: str
    asset_id: str
    occurred_at: datetime
    description: str

    def __post_init__(self) -> None:
        Identified.__init__(self, self.failure_id)

    def summary(self) -> str:
        return f"{self.failure_id} | {self.asset_id} | {self.description}"

@dataclass
class ModelVersion(Identified):
    version_id: str
    name: str
    notes: str = "Rule-based Sprint 1 baseline"

    def __post_init__(self) -> None:
        Identified.__init__(self, self.version_id)

    def summary(self) -> str:
        return f"{self.version_id} | {self.name}"

@dataclass
class WorkOrder(Identified):
    work_order_id: str
    alert_id: str
    asset_id: str
    priority: str
    due_at: datetime
    status: str = "open"
    technician_note: str = ""

    def __post_init__(self) -> None:
        Identified.__init__(self, self.work_order_id)

    def summary(self) -> str:
        return f"{self.work_order_id} | {self.asset_id} | {self.priority} | {self.status}"
