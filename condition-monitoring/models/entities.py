from dataclasses import dataclass
from datetime import date, datetime


@dataclass
class Asset:
    """
    Represents a machine monitored by the
    Predictive Maintenance system.
    """

    asset_id: str
    name: str
    asset_class: str
    criticality: str
    installed_on: date

    def __post_init__(self):
        if not self.asset_id.strip():
            raise ValueError("Asset ID cannot be empty")

        if not self.name.strip():
            raise ValueError("Asset name cannot be empty")

        if self.asset_class not in ("I", "II"):
            raise ValueError("Asset class must be I or II")

        if self.criticality not in ("A", "B", "C"):
            raise ValueError("Criticality must be A, B or C")


@dataclass
class Sensor:
    """
    Represents a sensor installed on a monitored asset.
    """

    sensor_id: str
    asset_id: str
    indicator: str
    unit: str

    def __post_init__(self):
        if not self.sensor_id.strip():
            raise ValueError("Sensor ID cannot be empty")

        if not self.asset_id.strip():
            raise ValueError("Asset ID cannot be empty")

        if self.indicator not in (
            "vibration_rms",
            "temperature",
            "current"
        ):
            raise ValueError("Invalid sensor indicator")

        if not self.unit.strip():
            raise ValueError("Sensor unit cannot be empty")


@dataclass
class Reading:
    """Represents an individual sensor reading."""

    sensor_id: str
    ts: datetime
    value: float
    valid: bool


@dataclass
class WindowFeature:
    """Stores calculated features for a 10-minute window."""

    asset_id: str
    window_end: datetime
    vibration_rms: float
    vibration_peak: float
    vibration_kurtosis: float
    temperature_mean: float
    temperature_slope: float
    current_mean: float
    anomaly_score: float | None = None


@dataclass
class Alert:
    """Represents a condition monitoring alert."""

    alert_id: str
    asset_id: str
    type: str
    indicator: str
    raised_at: datetime
    status: str = "new"
    work_order_id: str | None = None
    reviewed_by: str | None = None


@dataclass
class FailureEvent:
    """Represents a labelled machine failure."""

    failure_id: str
    asset_id: str
    failed_at: datetime
    failure_mode: str
    
@dataclass
class ModelVersion:
    """Stores performance and promotion details for a trained model."""

    version: str
    trained_on_to: datetime
    threshold: float
    recall_at_budget: float
    precision_test: float
    median_lead_hours: float
    promoted: bool = False
