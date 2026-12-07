# W2D1 - Lists, Tuples, Sets & Dictionaries

## Key Concepts

1. Lists
   - Ordered and mutable collections.
   - Allow duplicate values.
   - Common methods: append(), remove(), insert(), copy().

2. Tuples
   - Ordered and immutable collections.
   - Used to store values that should not change.

3. Sets
   - Unordered collections of unique values.
   - Support union, intersection and difference.

4. Dictionaries
   - Store data as key-value pairs.
   - Values can be added, accessed, updated and deleted.

5. Copy vs Reference
   - Reference assignment points to the same list.
   - copy() creates a separate shallow copy of the list.

## Application in MFG-CP-05

- Lists: Store multiple sensor readings.
- Tuples: Store fixed values.
- Sets: Store unique asset IDs.
- Dictionaries: Store asset and sensor details.

## Practical Example

```python
asset = {
    "asset_id": "A001",
    "name": "Motor",
    "class": "II",
    "criticality": "A"
}

print(asset["name"])
```
