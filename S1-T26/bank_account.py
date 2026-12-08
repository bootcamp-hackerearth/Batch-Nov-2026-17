class BankAccount:
    def __init__(self, balance):
        self.balance = balance
        self.history = []

    def deposit(self, amount):
        self.balance += amount
        self.history.append(f"Deposited: {amount}")

    def withdraw(self, amount):
        if amount > self.balance:
            raise ValueError("Insufficient funds")

        self.balance -= amount
        self.history.append(f"Withdrawn: {amount}")

    def show_history(self):
        for transaction in self.history:
            print(transaction)


account = BankAccount(1000)

account.deposit(500)
account.withdraw(300)

print("Balance:", account.balance)
print("Transaction history:")
account.show_history()

assert account.balance == 1200
assert len(account.history) == 2
assert account.history[0] == "Deposited: 500"
assert account.history[1] == "Withdrawn: 300"

print("All BankAccount checks passed")