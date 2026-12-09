# W2D2 – Collections Module & Sorting (S1-T19)

## 1. collections module
Python's `collections` module provides specialised containers:
- `Counter` counts occurrences of hashable values.
- `defaultdict` creates a default value for a missing key.
- `deque` supports efficient append/pop operations at both ends.
- `namedtuple` creates lightweight tuple-like records (dataclasses are often clearer for domain models).

## 2. Counter example
```python
from collections import Counter
statuses = ["new", "new", "confirmed", "false_alarm"]
counts = Counter(statuses)
print(counts["new"])  # 2
```

## 3. defaultdict example
```python
from collections import defaultdict
by_sensor = defaultdict(list)
for reading in readings:
    by_sensor[reading["sensor_id"]].append(reading)
```
This avoids repeatedly checking whether a key already exists.

## 4. Sorting
`sorted(items, key=...)` returns a new sorted list. `list.sort()` sorts a list in place. Sort timestamps before checking consecutive windows. A key function can select a dictionary field:
```python
latest_first = sorted(alerts, key=lambda item: item["raised_at"], reverse=True)
```

## 5. MFG-CP-05 use
Group readings by sensor with `defaultdict(list)`, count false alarms with `Counter`, and sort feature windows by `window_end` before checking persistence.

## 6. Quick revision
Use specialised collections when they make intent clearer; choose `sorted` when the original order must remain unchanged; always sort time-series records before time-based logic.
