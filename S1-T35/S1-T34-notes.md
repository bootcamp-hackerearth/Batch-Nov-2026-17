# W3D2 - Dunder (Magic) Methods

## Key Concepts

1. Dunder Methods
   - Special methods with double underscores
     before and after their names.
   - Define how objects behave in Python operations.

2. String Representation
   - __str__ provides a readable object representation.
   - __repr__ provides a detailed object representation.

3. Comparison Methods
   - __eq__ compares objects for equality.
   - __lt__ compares objects using less than.
   - These methods help compare and sort objects.

4. Arithmetic Methods
   - __add__ supports addition.
   - __sub__ supports subtraction.
   - __mul__ supports multiplication.

5. Collection Methods
   - __len__ returns the number of elements.
   - __iter__ allows iteration over an object.
   - __contains__ supports membership checking using in.

## Application in MFG-CP-05

- String representation: Display sensor reading details.
- Comparison: Compare and sort sensor readings.
- Arithmetic: Perform calculations on reading values.
- Collection methods: Manage collections of sensor readings.

## Practical Example

```python
class Reading:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return f"Vibration: {self.value} mm/s"

reading = Reading(7.2)
print(reading)
```