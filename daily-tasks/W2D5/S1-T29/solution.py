from abc import ABC, abstractmethod
from math import pi

class ReadOnlyAccount:
    def __init__(self, opening_balance):
        self._balance = float(opening_balance)
    @property
    def balance(self):
        return self._balance

class Shape(ABC):
    @abstractmethod
    def area(self) -> float: ...

class Circle(Shape):
    def __init__(self, radius): self.radius = radius
    def area(self): return pi*self.radius**2

class Rectangle(Shape):
    def __init__(self, width, height): self.width, self.height = width, height
    def area(self): return self.width*self.height

class Triangle(Shape):
    def __init__(self, base, height): self.base, self.height = base, height
    def area(self): return 0.5*self.base*self.height

if __name__ == "__main__":
    for shape in (Circle(2), Rectangle(3,4), Triangle(5,2)):
        print(type(shape).__name__, shape.area())
