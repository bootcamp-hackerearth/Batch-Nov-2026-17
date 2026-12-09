# W3D2 – Dunder (Magic) Methods (S1-T34)

## 1. What are dunder methods?
Dunder means **double underscore**. These are special methods with names such as `__init__`, `__str__`, `__repr__`, `__len__`, `__eq__` and `__lt__`. Python calls them for built-in operations.

## 2. Common methods
- `__init__(self, ...)`: initialise an object.
- `__str__(self)`: user-friendly text for `str()` and `print()`.
- `__repr__(self)`: developer-oriented representation.
- `__len__(self)`: behaviour for `len(object)`.
- `__eq__(self, other)`: equality comparison with `==`.
- `__lt__(self, other)`: ordering with `<`.
- `__iter__` and `__next__`: iteration protocol.

## 3. Example
```python
class ReadingBatch:
    def __init__(self, readings):
        self.readings = list(readings)

    def __len__(self):
        return len(self.readings)

    def __iter__(self):
        return iter(self.readings)

batch = ReadingBatch([4.2, 5.1, 6.0])
print(len(batch))       # 3
print(list(batch))      # [4.2, 5.1, 6.0]
```

## 4. MFG-CP-05 use
A small collection class can expose its number of readings through `len()` and allow a `for` loop over its records. Dataclasses already provide useful generated representations and equality behaviour.

## 5. Quick revision
Dunder methods connect custom objects to Python syntax and built-ins. Implement only the methods that make an object's behaviour natural and predictable.
