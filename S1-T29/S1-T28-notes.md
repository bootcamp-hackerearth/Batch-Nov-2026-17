# W2D5 - OOP Pillars, Modules & Virtual Environments

## Key Concepts

1. Encapsulation
   - Combines data and methods inside a class.
   - Properties help control access to attributes.
   - A read-only property allows reading but not
     direct assignment.

2. Abstraction
   - Hides implementation details.
   - Abstract classes define methods that subclasses
     must implement.

3. Inheritance and Polymorphism
   - Inheritance allows a class to reuse another
     class's attributes and methods.
   - Polymorphism allows different classes to provide
     different implementations of the same method.

4. Modules and Packages
   - A module is a Python file containing reusable code.
   - A package groups related Python modules.
   - The import statement accesses code from modules.

5. Virtual Environments
   - A virtual environment isolates project dependencies.
   - requirements.txt records required external packages.

## Application in MFG-CP-05

- Encapsulation: Control access to sensor attributes.
- Abstraction: Define common sensor operations.
- Inheritance: Reuse common sensor functionality.
- Polymorphism: Process different sensor types.
- Modules: Organize ingestion and detection code.
- Virtual environments: Isolate project dependencies.

## Practical Example

```python
class Sensor:
    def __init__(self, value):
        self._value = value

    @property
    def value(self):
        return self._value

sensor = Sensor(7.2)
print(sensor.value)
```