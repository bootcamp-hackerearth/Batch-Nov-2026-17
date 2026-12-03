from dataclasses import dataclass
from datetime import date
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
