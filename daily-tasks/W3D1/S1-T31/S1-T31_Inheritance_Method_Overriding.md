# W3D1 – Inheritance & Method Overriding (S1-T31)

## 1. Inheritance
Inheritance lets a child class reuse or specialise a parent class. The child class can call parent behaviour with `super()`.
```python
class Sensor:
    def __init__(self, sensor_id: str):
        self.sensor_id = sensor_id

class TemperatureSensor(Sensor):
    def __init__(self, sensor_id: str, unit: str = "C"):
        super().__init__(sensor_id)
        self.unit = unit
```

## 2. Method overriding
A child class overrides a method by defining a method with the same name and compatible purpose. Calls made through the child object use the child implementation.

## 3. When to use it
Use inheritance when the child truly is a specialised form of the parent and the shared contract is stable. Avoid deep inheritance trees for simple data records.

## 4. MFG-CP-05 use
A future sensor adapter might share a base interface while implementing device-specific reading behaviour. Sprint 1 domain records can remain simple dataclasses; inheritance is not required just to demonstrate OOP.

## 5. Quick revision
A child inherits parent behaviour, `super()` calls parent methods, overriding customises behaviour, and inheritance should model a real “is-a” relationship.
