# W1D5 - Functions, Scope & Comprehensions

## Key Concepts

1. Functions
   - Reusable blocks of code defined using def.
   - Parameters receive values and return sends back results.

2. Docstrings
   - Describe the purpose of a function.

3. Scope
   - Local variables are accessible inside a function.
   - Global variables are defined outside functions.
   - The global keyword allows modification of global variables.
   - The nonlocal keyword allows modification of variables
     in an enclosing function.

4. Comprehensions
   - A concise way to create lists, sets and dictionaries.

## Application in MFG-CP-05

Functions can be used to calculate sensor values.
Comprehensions can be used to filter sensor readings.

## Practical Example

```python
def average_vibration(readings):
    return sum(readings) / len(readings)

print(average_vibration([4.0, 5.0, 6.0]))
```