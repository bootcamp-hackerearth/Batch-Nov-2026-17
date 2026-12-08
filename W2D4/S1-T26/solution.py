class Book:
    count = 0
    def __init__(self, title, author, year):
        self.title, self.author, self.year = title, author, year
        Book.count += 1

    @classmethod
    def from_string(cls, text):
        title, author, year = text.split("|")
        return cls(title, author, int(year))

    @staticmethod
    def valid_year(year):
        return 1450 <= year <= 2100

class InsufficientFundsError(Exception): pass

class BankAccount:
    def __init__(self, owner, opening_balance=0):
        if opening_balance < 0: raise ValueError("Opening balance cannot be negative")
        self.owner = owner
        self._balance = float(opening_balance)
        self.history = [("opening", self._balance)]

    def deposit(self, amount):
        if amount <= 0: raise ValueError("Deposit must be positive")
        self._balance += amount
        self.history.append(("deposit", amount))

    def withdraw(self, amount):
        if amount <= 0: raise ValueError("Withdrawal must be positive")
        if amount > self._balance: raise InsufficientFundsError("Insufficient balance")
        self._balance -= amount
        self.history.append(("withdrawal", amount))

    @property
    def balance(self): return self._balance

if __name__ == "__main__":
    book = Book.from_string("Python Basics|A. Kumar|2024")
    assert Book.valid_year(book.year)
    account = BankAccount("Ravi", 1000)
    account.deposit(250); account.withdraw(300)
    assert account.balance == 950
    print(book.title, Book.count, account.balance, account.history)
