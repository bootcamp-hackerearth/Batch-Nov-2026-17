"""Closure, logging, timing and retry decorators."""
from functools import wraps
from time import perf_counter, sleep

def multiplier(factor: float):
    def multiply(value: float) -> float: return factor * value
    return multiply

def logged(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"Calling {func.__name__}")
        result = func(*args, **kwargs)
        print(f"{func.__name__} completed")
        return result
    return wrapper

def timed(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = perf_counter()
        try: return func(*args, **kwargs)
        finally: print(f"{func.__name__} took {perf_counter()-start:.6f}s")
    return wrapper

def retry(max_attempts: int = 3, delay: float = 0.0):
    if max_attempts < 1: raise ValueError("max_attempts must be at least one")
    def decorate(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, max_attempts+1):
                try: return func(*args, **kwargs)
                except Exception:
                    if attempt == max_attempts: raise
                    if delay: sleep(delay)
        return wrapper
    return decorate

@logged
@timed
def add(a, b): return a+b

if __name__ == "__main__":
    double = multiplier(2); print(double(21))
    print(add(5,7))
