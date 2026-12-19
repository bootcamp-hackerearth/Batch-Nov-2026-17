"""S1-T41 | Day 14 hands-on: exceptions, custom errors, context managers, type hints."""
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Optional


class InvalidAmountError(ValueError):
    pass


class InsufficientFundsError(Exception):
    pass


class Account:
    def __init__(self, balance: float = 0.0) -> None:
        self.balance = balance

    def withdraw(self, amount: float) -> float:
        if amount <= 0:
            raise InvalidAmountError(f"amount must be positive, got {amount}")
        if amount > self.balance:
            raise InsufficientFundsError(f"balance {self.balance} is less than {amount}")
        self.balance -= amount
        return self.balance


def safe_divide(a: str, b: str) -> Optional[float]:
    """try / except / else / finally demo on user-style input."""
    try:
        result = float(a) / float(b)
    except ValueError:
        print("not a number")
        return None
    except ZeroDivisionError:
        print("cannot divide by zero")
        return None
    else:
        print("division ok")
        return result
    finally:
        print("done")


@contextmanager
def opened(path: str):
    """Tiny context manager that reports opening and closing."""
    print("opening", Path(path).name)
    f = open(path, encoding="utf-8")
    try:
        yield f
    finally:
        f.close()
        print("closed")


def mean(values: list[float]) -> float:
    return sum(values) / len(values)


if __name__ == "__main__":
    print(safe_divide("10", "2"))
    safe_divide("x", "2")
    safe_divide("1", "0")
    acct = Account(100)
    for amt in (30, -5, 500):
        try:
            print("balance:", acct.withdraw(amt))
        except (InvalidAmountError, InsufficientFundsError) as exc:
            print(type(exc).__name__, "->", exc)
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "data.txt"
        p.write_text("2.0\n4.0\n")
        with opened(str(p)) as f:
            print(mean([float(x) for x in f]))
