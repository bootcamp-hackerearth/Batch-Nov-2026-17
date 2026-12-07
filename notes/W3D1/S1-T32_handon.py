"""S1-T32 | Day 11 hands-on: inheritance, super().__init__, method overriding."""


class Employee:
    def __init__(self, name: str, base_salary: float):
        self.name = name
        self.base_salary = base_salary

    def calculate_salary(self) -> float:
        return self.base_salary

    def __str__(self) -> str:
        return f"{type(self).__name__} {self.name}: {self.calculate_salary():.2f}"


class Manager(Employee):
    def __init__(self, name: str, base_salary: float, team=None):
        super().__init__(name, base_salary)
        self.team = list(team or [])

    def calculate_salary(self) -> float:              # override: bonus per team member
        return self.base_salary + 1000 * len(self.team)


class Engineer(Employee):
    def calculate_salary(self) -> float:              # override: fixed 10% allowance
        return self.base_salary * 1.10


class Intern(Employee):
    def calculate_salary(self) -> float:              # override: 60% of base
        return self.base_salary * 0.60


if __name__ == "__main__":
    eng, intern = Engineer("Ben", 5000), Intern("Chen", 2000)
    boss = Manager("Asha", 8000, team=[eng, intern])
    for person in (boss, eng, intern):                # polymorphism
        print(person)
    print(isinstance(boss, Employee), isinstance(eng, Manager))
    print([c.__name__ for c in Manager.__mro__])
