class InsufficientFundsError(Exception):
    pass


class InvalidAmountError(Exception):
    pass


class BankAccount:
    def __init__(self, balance: float) -> None:
        self._balance = balance

    @property
    def balance(self) -> float:
        return self._balance

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise InvalidAmountError("Amount must be positive")

        self._balance += amount

    def withdraw(self, amount: float) -> None:
        if amount <= 0:
            raise InvalidAmountError("Amount must be positive")

        if amount > self._balance:
            raise InsufficientFundsError("Insufficient funds")

        self._balance -= amount


account = BankAccount(1000)

account.deposit(500)
account.withdraw(200)

print("Current balance:", account.balance)

try:
    account.withdraw(2000)
except InsufficientFundsError as error:
    print("Error:", error)

try:
    account.deposit(-100)
except InvalidAmountError as error:
    print("Error:", error)