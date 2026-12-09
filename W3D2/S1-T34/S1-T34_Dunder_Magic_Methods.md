# W3D2 – Abstraction & OOP Design (S1-T34)


## 1. What Is It & Why Is It Used?
- **Abstraction:** Exposes the essential operations of an object while hiding implementation details.
- **Abstract class:** A base class that defines a common interface and may contain shared implementation.
- **Abstract method:** A method declared in an abstract base class that concrete subclasses must implement.
- **Interface idea:** A set of operations that callers can rely on, regardless of the internal implementation.

## 2. Example
```python
from abc import ABC, abstractmethod

class SensorReader(ABC):
    @abstractmethod
    def read_value(self):
        pass

class MockSensorReader(SensorReader):
    def read_value(self):
        return 4.8

reader = MockSensorReader()
print(reader.read_value())
```

## 3. Practical Application in MFG-CP-05
The application can depend on a common sensor-reader operation instead of knowing the details of every possible sensor source. A mock reader can be used in tests while a real adapter can be added later.

## 4. Quick 5-Point Summary
1. Abstraction focuses on what an object does.
2. Implementation details are kept behind a clear interface.
3. `ABC` is used to define abstract base classes.
4. `@abstractmethod` marks required methods.
5. Concrete subclasses implement the abstract operations.
