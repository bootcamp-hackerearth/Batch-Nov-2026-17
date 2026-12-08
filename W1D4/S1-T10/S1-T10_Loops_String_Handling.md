# W1D4 – Loops & String Handling (S1-T10)


## 1. What Is It & Why Is It Used?
- **`for` loop:** Repeats a block for each item in an iterable.
- **`while` loop:** Repeats while a condition remains true.
- **Nested loop:** A loop inside another loop; useful for working with grouped data.
- **String methods:** `.strip()`, `.lower()`, `.upper()`, `.split()` and `.replace()` help clean and process text.
- **Slicing:** Selects part of a sequence using `[start:stop:step]`.
- **f-string:** Formats values inside readable strings.

## 2. Examples
```python
indicators = ["vibration", "temperature", "current"]

for number, indicator in enumerate(indicators, start=1):
    print(number, indicator)

asset_id = "  m-101 "
clean_asset_id = asset_id.strip().upper()
print(clean_asset_id)

value = 78.456
print(f"Temperature: {value:.2f} C")
```

## 3. Practical Application in MFG-CP-05
Loops process multiple sensor readings and assets. String cleaning helps normalise asset and sensor identifiers before lookup. f-strings make CLI summaries and maintenance reports easier to read.


