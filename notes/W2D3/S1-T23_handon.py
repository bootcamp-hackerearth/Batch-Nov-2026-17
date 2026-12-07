"""S1-T23 | Day 8 hands-on: closures and decorators (@logged, @timed, @retry)."""
import functools
import time


# --- closure: returns a multiplier function -----------------------------------
def make_multiplier(factor):
    def multiply(x):
        return x * factor
    return multiply


# --- logging decorator --------------------------------------------------------
def logged(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f"calling {func.__name__}{args}")
        result = func(*args, **kwargs)
        print(f"{func.__name__} returned {result!r}")
        return result
    return wrapper


# --- @timed -------------------------------------------------------------------
def timed(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        print(f"{func.__name__} took {time.perf_counter() - start:.6f}s")
        return result
    return wrapper


# --- @retry(max_attempts) -----------------------------------------------------
def retry(max_attempts=3, delay=0.0):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    print(f"attempt {attempt} failed: {exc}")
                    if attempt == max_attempts:
                        raise
                    time.sleep(delay)
        return wrapper
    return decorator


_calls = {"n": 0}


@retry(max_attempts=3)
def flaky():
    _calls["n"] += 1
    if _calls["n"] < 3:
        raise ConnectionError("temporary failure")
    return "ok"


@logged
@timed
def add(a, b):
    return a + b


if __name__ == "__main__":
    double = make_multiplier(2)
    print(double(21))
    add(2, 3)
    print(flaky())
