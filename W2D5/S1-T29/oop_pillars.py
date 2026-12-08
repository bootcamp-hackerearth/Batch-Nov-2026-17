"""Read-only account balance and abstract Shape hierarchy."""
from abc import ABC, abstractmethod
from math import pi

class BankAccount:
    def __init__(self, balance: float):
        if balance < 0: raise ValueError("Balance cannot be negative")
        self._balance = balance
    @property
    def balance(self) -> float:
        return self._balance

class Shape(ABC):
    @abstractmethod
    def area(self) -> float: ...

class Circle(Shape):
    def __init__(self, radius: float):
        if radius <= 0: raise ValueError("Radius must be positive")
        self.radius = radius
    def area(self): return pi*self.radius**2

class Rectangle(Shape):
    def __init__(self, width: float, height: float):
        if width <= 0 or height <= 0: raise ValueError("Dimensions must be positive")
        self.width, self.height = width, height
    def area(self): return self.width*self.height

class Triangle(Shape):
    def __init__(self, base: float, height: float):
        if base <= 0 or height <= 0: raise ValueError("Dimensions must be positive")
        self.base, self.height = base, height
    def area(self): return 0.5*self.base*self.height

if __name__ == "__main__":
    account = BankAccount(1000)
    print(account.balance, [shape.area() for shape in (Circle(2), Rectangle(3,4), Triangle(3,4))])
