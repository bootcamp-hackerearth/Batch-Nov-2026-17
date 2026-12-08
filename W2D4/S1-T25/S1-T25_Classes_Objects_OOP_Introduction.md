# W2D4 – Classes, Objects & OOP Basics (S1-T25)


## 1. What Is It & Why Is It Used?
- **Class:** A blueprint that defines the data and behaviour its objects will have.
- **Object:** An instance created from a class.
- **Attribute:** Data stored on an object or class.
- **Method:** A function defined inside a class.
- **Constructor (`__init__`):** Initialises an object's attributes after it is created.
- **`self`:** Refers to the current instance inside an instance method.

## 2. Example
```python
class Asset:
    def __init__(self, asset_id, name, criticality):
        self.asset_id = asset_id
        self.name = name
        self.criticality = criticality

    def display(self):
        return f"{self.asset_id}: {self.name} ({self.criticality})"

motor = Asset("M-101", "Main Conveyor Motor", "A")
print(motor.display())
```

## 3. Practical Application in MFG-CP-05
The project represents an asset, sensor, reading and alert as separate objects or structured records. Each class keeps related data and behaviour together.


