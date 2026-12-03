from functools import wraps
from time import perf_counter

def reading_multiplier(factor):
    def multiply(reading):
        return reading * factor

    return multiply


def log_call(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"Executing: {func.__name__}")
        return func(*args, **kwargs)

    return wrapper


def timed(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = perf_counter()

        try:
            return func(*args, **kwargs)
        finally:
            elapsed = perf_counter() - start
            print(f"Execution time: {elapsed:.6f} seconds")

    return wrapper


def retry(max_attempts):
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)

                except ValueError:
                    print(f"Attempt {attempt} failed")

                    if attempt == max_attempts:
                        raise

        return wrapper

    return decorator


@log_call
@timed
def calculate_average(readings):
    return sum(readings) / len(readings)


@retry(max_attempts=3)
def validate_reading(reading):
    if reading < 0:
        raise ValueError("Invalid vibration reading")

    return reading


def demonstrate_decorators():
    print("DAY 8 - DECORATORS AND CLOSURES")

    print("\nCLOSURE")
    multiply_reading = reading_multiplier(2)
    print("Original reading:", 5.2)
    print("Multiplied reading:", multiply_reading(5.2))

    print("\nLOGGING AND TIMING")
    readings = [4.5, 5.2, 6.8]
    average = calculate_average(readings)
    print(f"Average vibration: {average:.2f} mm/s")

    print("\nRETRY DECORATOR")
    print("Valid reading:", validate_reading(5.2))

    try:
        validate_reading(-2.0)
    except ValueError as error:
        print(error)


if __name__ == "__main__":
    demonstrate_decorators()