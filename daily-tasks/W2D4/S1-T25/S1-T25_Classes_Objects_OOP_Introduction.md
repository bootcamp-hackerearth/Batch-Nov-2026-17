# W2D4 – Classes & Objects (OOP Introduction) (S1-T25)

## 1. Class and object
A **class** describes the data and behaviour that objects of that type share. An **object** is one instance of a class. `__init__` initialises an instance, and `self` refers to that instance.
```python
class Sensor:
    def __init__(self, sensor_id: str, asset_id: str):
        self.sensor_id = sensor_id
        self.asset_id = asset_id

sensor = Sensor("S-101", "M-100")
```

## 2. Attributes and methods
Attributes store object state. Methods define behaviour. Instance methods receive `self` automatically. Keep object responsibilities focused.

## 3. Dataclasses
`@dataclass` generates common methods such as `__init__` and a readable representation. It is useful for domain records whose main purpose is to hold structured data.
```python
from dataclasses import dataclass

@dataclass
class Asset:
    asset_id: str
    name: str
    criticality: str
```

## 4. MFG-CP-05 use
Represent Asset, Sensor, Reading, WindowFeature, Alert, FailureEvent, ModelVersion and WorkOrder as domain classes. Use explicit field names and convert to dictionaries when writing JSON.

## 5. Quick revision
A class is a blueprint, an object is an instance, attributes store state, methods define behaviour, and dataclasses reduce repetitive model code.
