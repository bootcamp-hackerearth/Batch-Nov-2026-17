class Employee:
    def __init__(self, name, base_salary):
        self.name, self.base_salary = name, base_salary
    def calculate_salary(self):
        return self.base_salary

class Manager(Employee):
    def __init__(self, name, base_salary, allowance):
        super().__init__(name, base_salary)
        self.allowance = allowance
    def calculate_salary(self):
        return super().calculate_salary() + self.allowance

class Engineer(Employee):
    def calculate_salary(self):
        return self.base_salary * 1.15

class Intern(Employee):
    def calculate_salary(self):
        return self.base_salary * 0.5

class BonusMixin:
    def bonus(self): return self.base_salary * 0.10

class Consultant(Engineer, BonusMixin):
    def calculate_salary(self):
        return super().calculate_salary() + self.bonus()

def payroll_report(employees):
    return [(employee.name, employee.calculate_salary()) for employee in employees]

if __name__ == "__main__":
    team = [Manager("Maya", 60000, 10000), Engineer("Arun", 50000),
            Intern("Nila", 20000), Consultant("Dev", 70000)]
    print(payroll_report(team))
    print(Consultant.__mro__)
