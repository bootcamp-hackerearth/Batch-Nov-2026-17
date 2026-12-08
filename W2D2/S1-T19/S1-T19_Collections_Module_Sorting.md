# W2D2 – Iterators, Generators & Advanced Collections (S1-T19)


## 1. What Is It & Why Is It Used?
- **Iterable:** An object that can return its items one at a time, such as a list or tuple.
- **Iterator:** An object that produces the next item when `next()` is called.
- **Generator:** A convenient way to create an iterator using `yield`.
- **`zip()`:** Combines items from multiple iterables by position.
- **`enumerate()`:** Produces an index together with each item.
- **`itertools`:** Provides tools for working efficiently with iterators.

## 2. Examples
```python
def valid_readings(rows):
    for row in rows:
        if row["valid"]:
            yield row

rows = [
    {"value": 4.2, "valid": True},
    {"value": 99.0, "valid": False},
]
for reading in valid_readings(rows):
    print(reading)
```

## 3. Practical Application in MFG-CP-05
A generator can validate and yield readings one at a time rather than creating another full list in memory. This is useful when processing a stream or a large batch of sensor data.

