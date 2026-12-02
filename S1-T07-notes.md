# S1-T07 — Python Setup, Variables & Data Types

## 1. Python

Python is a high-level programming language with readable syntax. It is used to develop applications, automate tasks, process data and implement algorithms.

In MFG-CP-05, Python is used to process sensor readings, calculate features and implement condition monitoring rules.

## 2. Python Interpreter and VS Code

The Python interpreter executes Python instructions.

VS Code is a code editor that helps developers write, execute and debug programs.

The Python extension provides Python-specific development features such as interpreter selection, syntax checking and debugging.

## 3. Variables

A variable is a name that refers to a value.

Example:

```python
asset_id = "A001"
temperature = 82.5
```

Variables help store information that can be reused during program execution.

Python is dynamically typed, which means the type is determined by the value assigned to a variable.

## 4. Basic Data Types

| Data Type | Description | Example |
|---|---|---|
| int | Whole numbers | 30 |
| float | Decimal numbers | 7.1 |
| str | Text | "Motor" |
| bool | True or False | True |
| NoneType | Absence of a value | None |

In MFG-CP-05, strings can represent asset IDs, floats can represent sensor readings, integers can represent time limits and booleans can represent reading validity.

## 5. The type() Function

The type() function identifies the data type of a value.

```python
temperature = 82.5
print(type(temperature))
```

Expected output:

```text
<class 'float'>
```

It helps developers understand and verify the types of values used in a program.

## 6. Input and Output

The input() function receives information from the user.

The print() function displays information.

```python
asset_name = input("Enter asset name: ")
print(asset_name)
```

The input() function returns a string.

## 7. Type Conversion

Type conversion changes a value from one data type to another.

```python
temperature = float("82.5")
count = int("30")
```

Type conversion is important when processing numeric values entered through a CLI.

## 8. Operators

Arithmetic operators perform calculations.

Examples include addition, subtraction, multiplication and division.

Comparison operators compare values and return True or False.

Logical operators such as and, or and not combine or modify conditions.

## 9. Conditional Statements

Conditional statements control which instructions execute based on a condition.

- if checks the first condition.
- elif checks another condition if the previous condition is false.
- else executes when none of the previous conditions are true.

Example:

```python
temperature = 90.0

if temperature > 85:
    print("Temperature exceeds limit")
else:
    print("Temperature within limit")
```

## 10. Python REPL

REPL stands for Read, Evaluate, Print and Loop.

It allows Python instructions to be executed interactively.

It is useful for exploring variables, checking data types and testing small expressions before writing a complete program.

## 11. Practical Application in MFG-CP-05

The project uses configuration values such as vibration limits, temperature limits, anomaly thresholds and sensor health durations.

Example:

```python
asset_id = "A001"
vibration_limit = 7.1
vibration_reading = 7.5

exceeds_limit = vibration_reading > vibration_limit

print(asset_id)
print(exceeds_limit)
```

Expected output:

```text
A001
True
```

This demonstrates how variables, floats, strings, booleans and comparison operators can be applied to manufacturing sensor monitoring.

This is only a learning example. The actual project requires the specified feature window and three-consecutive-window rules before generating a threshold alert.