# W2D3 – Decorators & Closures (S1-T22)

## 1. First-class functions
In Python, functions can be assigned to variables, passed as arguments and returned from other functions. This allows one function to wrap another.

## 2. Closures
A closure is an inner function that remembers values from its enclosing function even after the outer function has returned.
```python
def make_multiplier(factor: float):
    def multiply(value: float) -> float:
        return value * factor
    return multiply

double = make_multiplier(2)
```

## 3. Decorators
A decorator takes a function and returns a replacement or wrapper. The `@decorator` syntax applies it at function definition time.
```python
from functools import wraps
from time import perf_counter

def timed(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        start = perf_counter()
        try:
            return function(*args, **kwargs)
        finally:
            print(f"Elapsed: {perf_counter() - start:.6f}s")
    return wrapper
```
`*args` collects positional arguments; `**kwargs` collects keyword arguments. `wraps` preserves the original function's name and documentation.

## 4. MFG-CP-05 use
A timing decorator can measure a feature calculation or report function without changing its core logic. Keep decorators optional and avoid adding timing output to business results.

## 5. Quick revision
Closures remember enclosing values; decorators wrap functions; `wraps` preserves metadata; use `perf_counter` for elapsed-time measurement.
