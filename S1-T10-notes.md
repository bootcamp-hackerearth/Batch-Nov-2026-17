# W1D4 - Loops & String Handling

## Key Concepts

1. For Loop
   - Repeats a block of code for a sequence of values.

2. While Loop
   - Repeats a block of code while a condition is true.

3. Nested Loops
   - A loop inside another loop.

4. String Handling
   - Used to manipulate text using methods such as
     lower(), upper(), title(), split() and slicing.

5. F-Strings
   - Used to format strings with variable values.

## Application in MFG-CP-05

Loops can be used to process sensor readings repeatedly.
String handling can be used to format asset names and
sensor information.

## Practical Example

```python
for asset_id in range(1, 4):
    print(f"Asset {asset_id}")
```
