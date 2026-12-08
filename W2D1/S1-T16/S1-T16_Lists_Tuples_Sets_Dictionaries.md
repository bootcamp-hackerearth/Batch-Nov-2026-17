# W2D1 – Python Collections & Sorting (S1-T16)


## 1. What Is It & Why Is It Used?
- **List:** Ordered and mutable; allows duplicates.
- **Tuple:** Ordered and immutable.
- **Set:** Stores unique values; useful for membership checks.
- **Dictionary:** Stores key-value pairs; useful for looking up data by identifier.
- **`Counter`:** Counts how many times each item occurs.
- **`defaultdict`:** Creates a default value for a missing key.
- **Sorting:** Arranges values using `sorted()` or a list's `.sort()` method.

## 2. Examples
```python
asset_ids = ["M-101", "M-102", "M-101"]
unique_assets = set(asset_ids)

asset = {"asset_id": "M-101", "criticality": "A"}
print(asset["criticality"])

readings = [7.2, 4.1, 6.5]
print(sorted(readings, reverse=True))
```

## 3. Practical Application in MFG-CP-05
A list can hold incoming readings, a dictionary can store asset details by `asset_id`, and a set can help identify unique sensor IDs. Sorting alerts by timestamp or priority helps operators review important records first.


