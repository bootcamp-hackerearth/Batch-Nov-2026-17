"""Try/except/else/finally, domain exceptions, JSON context manager, type hints."""
import json
from pathlib import Path
from typing import Any

class InvalidAmountError(ValueError): pass
class InsufficientFundsError(ValueError): pass

def safe_calculate(a: float, operator: str, b: float) -> float:
    try:
        if operator == "+": result = a+b
        elif operator == "-": result = a-b
        elif operator == "*": result = a*b
        elif operator == "/":
            if b == 0: raise ZeroDivisionError("Cannot divide by zero")
            result = a/b
        else: raise ValueError("Unknown operator")
    except (ValueError, ZeroDivisionError):
        raise
    else:
        return result
    finally:
        pass  # A real CLI can log that the calculation attempt has finished.

class Account:
    def __init__(self, balance: float): self.balance = balance
    def deposit(self, amount: float) -> None:
        if amount <= 0: raise InvalidAmountError("Amount must be positive")
        self.balance += amount
    def withdraw(self, amount: float) -> None:
        if amount <= 0: raise InvalidAmountError("Amount must be positive")
        if amount > self.balance: raise InsufficientFundsError("Insufficient funds")
        self.balance -= amount

def save_json(path: str, records: list[dict[str, Any]]) -> None:
    target = Path(path); target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8") as file:
        json.dump(records, file, indent=4)

def load_json(path: str) -> list[dict[str, Any]]:
    with Path(path).open(encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, list): raise ValueError("Expected a JSON list")
    return data

if __name__ == "__main__":
    account = Account(100); account.deposit(50)
    save_json("data/account.json", [{"balance":account.balance}])
    print(safe_calculate(8, "/", 2), load_json("data/account.json"))
