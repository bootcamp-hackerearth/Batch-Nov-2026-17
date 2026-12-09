# W3D4 – Exceptions, Context Managers & Type Hints (S1-T40)


## 1. What Is It & Why Is It Used?
- **Exception:** An event that interrupts normal program flow when an error occurs.
- **`try` / `except`:** Runs code that may fail and handles selected errors.
- **`else`:** Runs when the `try` block completes without an exception.
- **`finally`:** Runs whether an exception occurred or not.
- **Custom exception:** An application-specific exception class.
- **Context manager:** Manages setup and cleanup around a block of code; commonly used with `with`.
- **Type hint:** An annotation that describes the expected type of a variable, parameter or return value. Python does not enforce ordinary type hints at runtime.

## 2. Example
```python
def read_limit(value: str) -> float:
    try:
        limit = float(value)
    except ValueError as error:
        raise ValueError("Limit must be numeric") from error
    return limit

with open("limits.txt", "w", encoding="utf-8") as file:
    file.write("7.1")
```

## 3. Practical Application in MFG-CP-05
The storage layer handles missing or invalid JSON files, and `with` ensures files are closed correctly. Type hints make function contracts clearer for reading validation, feature calculation and work-order creation.

## 4. Quick 5-Point Summary
1. Exceptions represent errors during execution.
2. Catch only errors the code can handle.
3. `finally` is used for cleanup that must happen.
4. Context managers manage resources through `with`.
5. Type hints document expected types and support static checking.
