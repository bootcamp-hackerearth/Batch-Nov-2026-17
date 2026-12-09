# W3D1 – Inheritance & Polymorphism (S1-T31)


## 1. What Is It & Why Is It Used?
- **Inheritance:** A class can reuse and extend attributes and methods from another class.
- **Parent/base class:** The class whose behaviour is inherited.
- **Child/derived class:** The class that inherits and may add or change behaviour.
- **Method overriding:** A child class provides its own implementation of an inherited method.
- **Polymorphism:** Different object types can be used through a common interface.
- **`super()`:** Gives access to methods in the next class in the method resolution order.

## 2. Example
```python
class Machine:
    def status(self):
        return "Machine is registered"

class Motor(Machine):
    def status(self):
        return "Motor is running"

class Pump(Machine):
    def status(self):
        return "Pump is running"

for machine in (Motor(), Pump()):
    print(machine.status())
```

## 3. Practical Application in MFG-CP-05
A shared base type can define common asset behaviour, while specialised asset types can override a method when they need different behaviour. Polymorphism allows the caller to use the same method name for different asset types.
