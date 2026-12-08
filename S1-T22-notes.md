# W2D3 - Decorators & Closures

## Key Concepts

1. Closures
   - An inner function that remembers variables from
     its enclosing function.
   - Used to retain values even after the outer
     function finishes execution.

2. Decorators
   - Modify or extend the behaviour of a function
     without changing its original code.
   - Applied using the @ symbol.

3. Logging Decorator
   - Records when a function is called.

4. Timed Decorator
   - Measures the execution time of a function.

5. Retry Decorator
   - Repeats a function when it fails, up to a
     specified number of attempts.

## Application in MFG-CP-05

- Closures: Retain asset-specific threshold values.
- Logging: Record sensor processing activities.
- Timed: Measure sensor data processing time.
- Retry: Retry failed sensor data operations.

## Practical Example

```python
def asset_limit(limit):
    def check(value):
        return value > limit
    return check

check_vibration = asset_limit(7.1)
print(check_vibration(7.2))
```