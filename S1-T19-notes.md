# W2D2 - Collections Module & Sorting

## Key Concepts

1. Counter
   - Counts the occurrences of elements in a collection.
   - most_common() returns the most frequently occurring elements.

2. defaultdict
   - Provides a default value for missing dictionary keys.
   - defaultdict(list) is useful for grouping records.

3. namedtuple
   - Creates tuples with named fields.
   - Makes values easier to access and understand.

4. Sorting
   - sorted() returns a new sorted collection.
   - reverse=True sorts values in descending order.
   - The key parameter specifies the value used for sorting.

## Application in MFG-CP-05

- Counter: Count alerts by type.
- defaultdict: Group sensor readings by asset.
- namedtuple: Represent sensor records.
- Sorting: Arrange sensor readings by value.

## Practical Example

```python
from collections import Counter

alerts = ["threshold", "anomaly", "threshold"]
print(Counter(alerts))
```