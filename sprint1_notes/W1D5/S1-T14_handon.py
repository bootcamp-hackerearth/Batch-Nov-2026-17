"""S1-T14 | Day 5 hands-on: functions with docstrings, scope, comprehensions."""


# --- calculator refactored into functions ------------------------------------
def add(a: float, b: float) -> float:
    """Return a + b."""
    return a + b


def subtract(a: float, b: float) -> float:
    """Return a - b."""
    return a - b


def multiply(a: float, b: float) -> float:
    """Return a * b."""
    return a * b


def divide(a: float, b: float) -> float:
    """Return a / b; raises ZeroDivisionError when b is 0."""
    return a / b


OPERATIONS = {"+": add, "-": subtract, "*": multiply, "/": divide}


def calculate(a: float, op: str, b: float) -> float:
    """Look up the operator in OPERATIONS and apply it."""
    return OPERATIONS[op](a, b)


# --- scope: local, global, nonlocal ------------------------------------------
counter = 0                      # global


def increment_global() -> None:
    global counter
    counter += 1


def make_counter():
    count = 0                    # enclosing scope

    def step() -> int:
        nonlocal count
        count += 1
        return count

    return step


# --- comprehensions ----------------------------------------------------------
def valid_vibration(v: float) -> bool:
    return 0 <= v <= 100


if __name__ == "__main__":
    print(calculate(8, "*", 2))
    increment_global(); increment_global()
    print("global counter:", counter)
    c = make_counter(); c(); print("closure counter:", c())
    values = [2.1, -1, 3.0, 150, 4.4]
    print([v for v in values if valid_vibration(v)])          # list comprehension
    print({v: round(v * 2, 1) for v in values if v > 0})        # dict comprehension
    print({len(str(v)) for v in values})                        # set comprehension
