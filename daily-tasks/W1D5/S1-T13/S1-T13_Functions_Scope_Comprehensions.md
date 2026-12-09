# W1D5 – Functions, Scope & Comprehensions (S1-T13)

## 1. Functions
A function packages a named operation so it can be reused and tested independently. Define it with `def`, pass inputs as parameters and return a result rather than relying on printed output.
```python
def vibration_exceeded(value: float, limit: float) -> bool:
    return value > limit
```

## 2. Parameters and return values
- **Positional arguments** are matched by position.
- **Keyword arguments** are matched by parameter name.
- **Default arguments** provide optional values.
- `return` sends a result to the caller; `print` only displays it.
- Keep functions focused on one responsibility.

## 3. Scope
A local variable exists inside its function. A module-level constant can be read throughout a module. Avoid changing global state inside functions because it makes behaviour harder to predict and test.

## 4. Comprehensions
A list comprehension builds a list from an iterable:
```python
valid_values = [r["value"] for r in readings if r.get("valid", False)]
```
A dictionary comprehension builds key-value mappings. Use a normal loop when the comprehension becomes difficult to read.

## 5. MFG-CP-05 use
Feature calculation, timestamp validation, threshold checks and alert evaluation should be separate functions. Pure functions are especially useful: the same input gives the same output and no file or network state is changed.

## 6. Quick revision
Functions improve reuse and testing; scope controls where names are available; comprehensions express simple transformations; keep business logic small and testable.
