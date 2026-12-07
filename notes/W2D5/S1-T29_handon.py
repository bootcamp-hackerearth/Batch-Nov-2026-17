"""S1-T29 | Day 10 hands-on: read-only property, abstract class, polymorphism.

Package/venv part (run in a terminal):
    python -m venv .venv
    pip install -r requirements.txt
    mkdir shapes && touch shapes/__init__.py      # a package is a folder with __init__.py
"""
import math
from abc import ABC, abstractmethod


class BankAccount:
    def __init__(self, owner: str, balance: float = 0.0):
        self.owner = owner
        self._balance = balance

    @property
    def balance(self) -> float:        # read-only: no setter defined
        return self._balance

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("amount must be positive")
        self._balance += amount

    def withdraw(self, amount: float) -> None:
        if amount <= 0 or amount > self._balance:
            raise ValueError("invalid withdrawal")
        self._balance -= amount


class Shape(ABC):
    @abstractmethod
    def area(self) -> float: ...

    @abstractmethod
    def perimeter(self) -> float: ...


class Circle(Shape):
    def __init__(self, r: float):
        self.r = r

    def area(self) -> float:
        return math.pi * self.r ** 2

    def perimeter(self) -> float:
        return 2 * math.pi * self.r


class Rectangle(Shape):
    def __init__(self, w: float, h: float):
        self.w, self.h = w, h

    def area(self) -> float:
        return self.w * self.h

    def perimeter(self) -> float:
        return 2 * (self.w + self.h)


class Triangle(Shape):
    def __init__(self, a: float, b: float, c: float):
        self.a, self.b, self.c = a, b, c

    def area(self) -> float:          # Heron's formula
        s = self.perimeter() / 2
        return math.sqrt(s * (s - self.a) * (s - self.b) * (s - self.c))

    def perimeter(self) -> float:
        return self.a + self.b + self.c


if __name__ == "__main__":
    acct = BankAccount("Asha", 100)
    acct.deposit(50)
    print(acct.balance)
    try:
        acct.balance = 1          # read-only property
    except AttributeError as exc:
        print("cannot set balance:", exc)
    try:
        Shape()
    except TypeError as exc:
        print("abstract:", exc)
    for shape in (Circle(1), Rectangle(2, 3), Triangle(3, 4, 5)):
        print(type(shape).__name__, round(shape.area(), 2), round(shape.perimeter(), 2))
