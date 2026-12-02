from dataclasses import dataclass
from typing import Optional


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