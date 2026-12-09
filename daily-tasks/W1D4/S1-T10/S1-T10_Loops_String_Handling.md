# W1D4 – Loops & String Handling (S1-T10)

## 1. Loops
A `for` loop processes each item in an iterable. A `while` loop repeats while a condition remains true. Use `break` to stop a loop and `continue` to skip to the next iteration.
```python
readings = [4.2, 5.1, 8.0]
for value in readings:
    if value > 7.1:
        print("Vibration warning:", value)
```

## 2. Useful loop patterns
- `range(n)` generates integer positions.
- `enumerate(items)` provides an index and item.
- `zip(a, b)` processes two iterables together.
- `sum()` and `max()` often replace manual accumulation.
- Avoid modifying a list while iterating over that same list.

## 3. String handling
Strings are immutable sequences of characters. Useful operations include `.strip()`, `.lower()`, `.upper()`, `.split()`, `.replace()` and `.startswith()`. Use f-strings to format output:
```python
sensor_id = "  s-101 "
normalised = sensor_id.strip().upper()
print(f"Sensor: {normalised}")
```

## 4. Input validation
CLI input arrives as text. Strip surrounding whitespace, normalise identifiers and convert numeric values inside `try/except`. Do not silently turn malformed timestamps into the current time.

## 5. MFG-CP-05 use
Loops group readings by sensor, scan recent windows and check three consecutive threshold results. String handling normalises IDs and parses ISO-8601 timestamps.

## 6. Quick revision
Choose `for` for known collections, `while` for condition-driven repetition, use built-ins where possible, and normalise/validate strings at input boundaries.
