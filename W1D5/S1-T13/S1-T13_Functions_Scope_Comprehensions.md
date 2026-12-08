# W1D5 – Python Functions, Scope & Comprehensions (S1-T13)


## 1. What Is It & Why Is It Used?
- **Function:** A reusable block of code that performs a specific task.
- **Parameter:** A name in a function definition that receives an input.
- **Argument:** The actual value passed when calling the function.
- **Return value:** The result sent back to the caller using `return`.
- **Scope:** The part of a program where a name can be accessed.
- **Comprehension:** A concise way to create a list, set or dictionary from an iterable.

## 2. Examples
```python
def is_valid_temperature(value):
    return -40 <= value <= 250

readings = [70, 85, 270, 65]
valid_readings = [value for value in readings if is_valid_temperature(value)]
print(valid_readings)
```

A local variable is created inside a function. A global variable is defined at module level. `global` is used when a function needs to reassign a module-level name; `nonlocal` is used to reassign a name in an enclosing function scope.

## 3. Practical Application in MFG-CP-05
Functions separate responsibilities such as validating readings, calculating window features and checking alert conditions. Comprehensions can select valid readings or build a list of asset identifiers.

