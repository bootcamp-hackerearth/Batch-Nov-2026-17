"""Reusable decorators demonstrating closures, wraps and decorator arguments."""
from functools import wraps
from time import perf_counter
from typing import Any, Callable, TypeVar, cast

F = TypeVar("F", bound=Callable[..., Any])

def timed(label: str = "Function") -> Callable[[F], F]:
    """Decorator factory: label is captured by the closure."""
    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            started = perf_counter()
            try:
                return func(*args, **kwargs)
            finally:
                elapsed = perf_counter() - started
                print(f"[TIMING] {label} {func.__name__}: {elapsed:.6f}s")
        return cast(F, wrapper)
    return decorator

def logged(func: F) -> F:
    """Basic logging decorator preserving the wrapped function metadata."""
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        print(f"[LOG] Calling {func.__name__}")
        return func(*args, **kwargs)
    return cast(F, wrapper)
