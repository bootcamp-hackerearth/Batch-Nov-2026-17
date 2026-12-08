class Money:
    def __init__(self, amount):
        self.amount = amount

    def __str__(self):
        return f"Rs. {self.amount:.2f}"

    def __repr__(self):
        return f"Money({self.amount})"
    
    def __eq__(self, other):
        return self.amount == other.amount

    def __lt__(self, other):
        return self.amount < other.amount

money = Money(500)

print("String:", str(money))
print("Representation:", repr(money))
m1 = Money(500)
m2 = Money(200)
m3 = Money(500)

print("Equal:", m1 == m3)
print("Less than:", m2 < m1)

amounts = [Money(500), Money(200), Money(1000)]

print("Before sorting:", amounts)
print("After sorting:", sorted(amounts))