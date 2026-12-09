import json
from pathlib import Path
from typing import Any

class InsufficientFundsError(Exception): pass
class InvalidAmountError(Exception): pass

def safe_divide(a_text: str, b_text: str):
    try:
        a, b = float(a_text), float(b_text)
        if b == 0: raise ZeroDivisionError("Cannot divide by zero")
        result = a/b
    except ValueError:
        print("Please enter numeric values.")
        return None
    except ZeroDivisionError as error:
        print(error)
        return None
    else:
        print("Calculation successful.")
        return result
    finally:
        print("Calculator operation finished.")

class Wallet:
    def __init__(self, balance: float = 0.0):
        self.balance = balance
    def withdraw(self, amount: float) -> float:
        if amount <= 0: raise InvalidAmountError("Amount must be positive")
        if amount > self.balance: raise InsufficientFundsError("Insufficient funds")
        self.balance -= amount
        return self.balance

def save_json(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(records, file, indent=4)

if __name__ == "__main__":
    print(safe_divide("10", "2"))
    wallet = Wallet(500)
    print(wallet.withdraw(100))
