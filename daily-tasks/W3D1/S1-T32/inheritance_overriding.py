"""Employee hierarchy, super(), overriding, mixin, MRO and polymorphism."""
class Employee:
    def __init__(self, name: str, base_salary: float):
        self.name, self.base_salary = name, base_salary
    def salary(self) -> float: return self.base_salary

class Manager(Employee):
    def __init__(self, name, base_salary, team_allowance):
        super().__init__(name, base_salary); self.team_allowance = team_allowance
    def salary(self): return self.base_salary + self.team_allowance

class Engineer(Employee):
    def __init__(self, name, base_salary, project_bonus):
        super().__init__(name, base_salary); self.project_bonus = project_bonus
    def salary(self): return self.base_salary + self.project_bonus

class Intern(Employee):
    def salary(self): return self.base_salary * 0.5

class AuditMixin:
    def audit_label(self): return f"Payroll record for {self.name}"

class Consultant(Engineer, AuditMixin): pass

def payroll(employees: list[Employee]) -> list[tuple[str,float]]:
    return [(employee.name, employee.salary()) for employee in employees]

if __name__ == "__main__":
    people = [Manager("Maya",50000,10000), Engineer("Arun",40000,5000),
              Intern("Kavi",20000), Consultant("Ravi",45000,8000)]
    print(payroll(people)); print(Consultant.__mro__)
