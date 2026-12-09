# W2D1 – Lists, Tuples, Sets & Dictionaries (S1-T16)

## 1. Lists
A list is an ordered, mutable collection. Use it when items may be added, removed or sorted.
```python
readings = [4.1, 4.5, 5.2]
readings.append(6.0)
```

## 2. Tuples
A tuple is ordered but immutable. It is useful for a fixed group of values, such as a physical range:
```python
temperature_range = (-40.0, 250.0)
```

## 3. Sets
A set stores unique values and supports fast membership checks. It is useful for detecting duplicate sensor/timestamp pairs or collecting unique sensor IDs.
```python
sensor_ids = {"S-101", "S-102", "S-101"}
```

## 4. Dictionaries
A dictionary maps keys to values. It is a natural representation for one JSON record:
```python
reading = {
    "sensor_id": "S-101",
    "indicator": "vibration_rms",
    "value": 5.4,
    "valid": True,
}
```
Use `.get()` when a key may be absent; use direct indexing when the key is required.

## 5. Choosing a collection
Use a list for ordered records, a tuple for fixed groups, a set for uniqueness, and a dictionary for named fields. A list of dictionaries is a simple in-memory representation of JSON data.

## 6. MFG-CP-05 use
Assets, sensors, readings, feature windows and alerts are loaded as lists of dictionaries. A set can enforce the `(sensor_id, ts)` uniqueness rule. Feature calculations filter records by asset and indicator.
