# W3D4 – Exceptions, Context Managers & Type Hints (S1-T40)

## 1. Exceptions
An exception reports an error during execution. Use `try` for risky operations and catch only errors the program can handle.
```python
try:
    value = float(user_input)
except ValueError:
    print("Enter a numeric value.")
else:
    print("Accepted:", value)
finally:
    print("Input step finished.")
```
`else` runs when no exception occurs; `finally` runs whether an exception occurred or not. Raise `ValueError` for invalid business input.

## 2. Custom exceptions
A custom exception gives a domain-specific error a clear name:
```python
class InvalidReadingError(ValueError):
    pass
```
Use it when callers need to distinguish one failure type from another.

## 3. Context managers
The `with` statement manages setup and cleanup. Files are automatically closed:
```python
with open("readings.json", encoding="utf-8") as file:
    content = file.read()
```

## 4. Type hints
Type hints document expected values and help static tools find mistakes:
```python
def is_valid(value: float, limit: float) -> bool:
    return value <= limit
```
They do not automatically validate input at runtime.

## 5. MFG-CP-05 use
Validate ISO timestamps and sensor values at ingestion, use `with` for JSON/file access, raise clear errors for duplicate IDs or invalid transitions, and annotate service functions.

## 6. Quick revision
Catch specific exceptions, use `else` and `finally` correctly, use context managers for resources, and add type hints to make interfaces clearer.
