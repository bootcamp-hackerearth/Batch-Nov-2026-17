class Employee:
    def __init__(self, name, salary):
        self.name = name
        self.salary = salary

    def calculate_salary(self):
        return self.salary

class Manager(Employee):
    def __init__(self, name, salary):
        super().__init__(name, salary)
        
class Engineer(Employee):
    def __init__(self, name, salary, bonus):
        super().__init__(name, salary)
        self.bonus = bonus

    def calculate_salary(self):
        return self.salary + self.bonus


class Intern(Employee):
    def __init__(self, name, salary):
        super().__init__(name, salary)

    def calculate_salary(self):
        return self.salary / 2
    
class ConsultantMixin:
    def consultant_role(self):
        print("Provides consulting services")


class Consultant(Engineer, ConsultantMixin):
    pass

def payroll(employee):
    print(f"{employee.name}: {employee.calculate_salary():.2f}")


employee = Employee("A", 30000)
manager = Manager("B", 60000)
engineer = Engineer("C", 40000, 5000)
intern = Intern("D", 20000)
consultant = Consultant("E", 50000, 10000)

employees = [employee, manager, engineer, intern, consultant]

print("Employee Payroll")

for emp in employees:
    payroll(emp)

print("\nConsultant Role:")
consultant.consultant_role()

print("\nMethod Resolution Order:")

for cls in Consultant.__mro__:
    print(cls.__name__)