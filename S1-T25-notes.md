# W2D4 - Classes & Objects (OOP Introduction)

## Key Concepts

1. Classes and Objects
   - A class is a blueprint for creating objects.
   - An object is an instance of a class.

2. Constructor and Instance Attributes
   - __init__() initializes an object's attributes.
   - self refers to the current object.
   - Instance attributes belong to individual objects.

3. Class Attributes
   - Attributes shared by all objects of a class.
   - Used to maintain common information.

4. Class Methods
   - Defined using @classmethod.
   - Receive the class through the cls parameter.
   - Can be used to create objects in different ways.

5. Static Methods
   - Defined using @staticmethod.
   - Do not require self or cls.
   - Useful for validation and utility operations.

## Application in MFG-CP-05

- Classes can represent assets and sensors.
- Objects represent individual assets or sensors.
- Instance attributes store their individual details.
- Static methods can validate sensor values.

## Practical Example

```python
class Asset:
    def __init__(self, asset_id, name):
        self.asset_id = asset_id
        self.name = name

asset = Asset("A001", "Motor")

print(asset.asset_id)
print(asset.name)
```