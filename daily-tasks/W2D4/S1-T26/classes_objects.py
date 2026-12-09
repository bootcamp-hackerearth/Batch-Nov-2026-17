"""Book class methods/static methods and a bank account with history."""
class Book:
    count = 0
    def __init__(self, title: str, year: int):
        if not self.valid_year(year): raise ValueError("Invalid publication year")
        self.title, self.year = title, year
        Book.count += 1
    @classmethod
    def from_string(cls, text: str):
        title, year = text.rsplit(",", 1)
        return cls(title.strip(), int(year))
    @staticmethod
    def valid_year(year: int) -> bool:
        return 1450 <= year <= 2100

class InsufficientFundsError(Exception): pass
class BankAccount:
    def __init__(self, opening_balance: float = 0):
        if opening_balance < 0: raise ValueError("Opening balance cannot be negative")
        self.balance = opening_balance
        self.history = [("opening", opening_balance)]
    def deposit(self, amount: float):
        if amount <= 0: raise ValueError("Deposit must be positive")
        self.balance += amount; self.history.append(("deposit", amount))
    def withdraw(self, amount: float):
        if amount <= 0: raise ValueError("Withdrawal must be positive")
        if amount > self.balance: raise InsufficientFundsError("Insufficient funds")
        self.balance -= amount; self.history.append(("withdraw", amount))

if __name__ == "__main__":
    b = Book.from_string("Python Basics, 2024")
    account = BankAccount(500); account.deposit(100); account.withdraw(50)
    assert account.balance == 550
    print(b.title, Book.count, account.balance, account.history)
