from oop_package.bank_account import BankAccount
from oop_package.shapes import Circle, Rectangle, Triangle

account = BankAccount(1000)

account.deposit(500)
account.withdraw(300)

print("Bank Account")
print("Balance:", account.balance)
account.show_history()

print("\nShape Areas")

circle = Circle(5)
rectangle = Rectangle(4, 6)
triangle = Triangle(4, 5)

print(f"Circle: {circle.area():.2f}")
print(f"Rectangle: {rectangle.area():.2f}")
print(f"Triangle: {triangle.area():.2f}")