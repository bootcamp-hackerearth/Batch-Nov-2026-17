# W3D3 – Magic Methods & Operator Overloading (S1-T37)


## 1. What Is It & Why Is It Used?
- **Magic/dunder methods:** Special methods with double underscores at the beginning and end of their names.
- **`__init__`:** Initialises an object.
- **`__str__`:** Defines a readable string representation.
- **`__repr__`:** Defines a developer-oriented representation.
- **`__len__`:** Defines the result of `len(object)`.
- **Operator overloading:** Defines how operators such as `+`, `==` or `<` behave for a custom class.

## 2. Example
```python
class FeatureWindow:
    def __init__(self, asset_id, reading_count):
        self.asset_id = asset_id
        self.reading_count = reading_count

    def __str__(self):
        return f"{self.asset_id}: {self.reading_count} readings"

    def __len__(self):
        return self.reading_count

window = FeatureWindow("M-101", 6)
print(window)
print(len(window))
```

## 3. Practical Application in MFG-CP-05
A feature-window object can provide a readable representation in CLI output. Implementing selected special methods can make project objects easier to inspect and use naturally.

## 4. Quick 5-Point Summary
1. Dunder methods are part of Python's data model.
2. Python calls them for built-in operations.
3. `__str__` is intended for readable output.
4. `__repr__` is useful for debugging.
5. Operator overloading customises supported operators for a class.
