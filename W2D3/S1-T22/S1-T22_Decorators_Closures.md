# W2D3 – Decorators & Closures (S1-T22)


## 1. What Is It & Why Is It Used?
- **First-class function:** A function can be stored in a variable, passed to another function and returned from a function.
- **Closure:** An inner function that remembers values from its enclosing function after the outer function has finished.
- **Decorator:** A function that wraps another function to add behaviour without changing its main code.
- **`*args` and `**kwargs`:** Allow a wrapper to accept positional and keyword arguments.

## 2. Example
```python
from functools import wraps

def log_call(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        print(f"Running {function.__name__}")
        return function(*args, **kwargs)
    return wrapper

@log_call
def calculate_average(values):
    return sum(values) / len(values)

print(calculate_average([4.0, 5.0, 6.0]))
```

## 3. Practical Application in MFG-CP-05
A decorator can add logging or execution-time measurement around feature calculations or model evaluation without mixing that extra behaviour into the calculation itself.


