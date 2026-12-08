from functools import wraps
from time import perf_counter, sleep

def multiplier(factor):
    def multiply(value):
        return factor * value
    return multiply

def log_calls(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        print(f"Calling {function.__name__}")
        result = function(*args, **kwargs)
        print(f"{function.__name__} completed")
        return result
    return wrapper

def timed(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        started = perf_counter()
        try:
            return function(*args, **kwargs)
        finally:
            print(f"{function.__name__} took {perf_counter()-started:.6f}s")
    return wrapper

def retry(max_attempts=3, delay=0):
    def decorate(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            for attempt in range(1, max_attempts+1):
                try: return function(*args, **kwargs)
                except Exception:
                    if attempt == max_attempts: raise
                    if delay: sleep(delay)
        return wrapper
    return decorate

@log_calls
@timed
def add(a, b):
    return a+b

if __name__ == "__main__":
    triple = multiplier(3)
    print(triple(8))
    print(add(4, 5))
