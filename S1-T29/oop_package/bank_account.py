class BankAccount:
    def __init__(self, balance):
        self._balance = balance
        self.history = []

    @property
    def balance(self):
        return self._balance

    def deposit(self, amount):
        self._balance += amount
        self.history.append(f"Deposited: {amount}")

    def withdraw(self, amount):
        if amount > self._balance:
            raise ValueError("Insufficient funds")

        self._balance -= amount
        self.history.append(f"Withdrawn: {amount}")

    def show_history(self):
        for transaction in self.history:
            print(transaction)