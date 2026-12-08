# W3D1 - Inheritance & Method Overriding

## Key Concepts

1. Inheritance
   - Allows a child class to reuse the attributes
     and methods of a parent class.
   - super().__init__() calls the parent constructor.

2. Method Overriding
   - Allows a child class to provide its own
     implementation of a parent class method.

3. Multiple Inheritance and Mixin
   - Multiple inheritance allows a class to inherit
     from more than one parent class.
   - A mixin provides additional functionality.

4. Method Resolution Order (MRO)
   - Determines the order in which Python searches
     for methods in parent classes.
   - __mro__ displays this order.

5. Polymorphism
   - Allows different objects to use the same method
     with different implementations.

## Application in MFG-CP-05

- Inheritance: Reuse common sensor attributes.
- Method overriding: Implement different behaviour
  for vibration and temperature sensors.
- Mixins: Share additional functionality.
- Polymorphism: Process different sensor objects
  using a common method.

## Practical Example

```python
class Sensor:
    def __init__(self, sensor_id):
        self.sensor_id = sensor_id

    def display(self):
        print("Sensor:", self.sensor_id)

class VibrationSensor(Sensor):
    def __init__(self, sensor_id):
        super().__init__(sensor_id)

    def display(self):
        print("Vibration sensor:", self.sensor_id)

sensor = VibrationSensor("S001")
sensor.display()
```