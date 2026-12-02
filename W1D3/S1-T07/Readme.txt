# Python Setup, Variables & Data Types

## 1. Python Introduction

Python is a high-level, interpreted, general-purpose programming language known for its simple syntax and readability.

## 2. Python Installation and Setup

- **Python:** Programming language used to develop applications.
- **Interpreter:** Executes Python code.
- **IDE:** Software used to write and execute code.
- **VS Code:** Code editor used for Python development.
- **PIP:** Package manager used to install Python libraries.

### Important Commands

**`python --version`**

Checks the installed Python version.

**`python filename.py`**

Executes a Python file.

**`pip --version`**

Checks the installed PIP version.

**`pip install package-name`**

Installs a Python package.

## 3. Variables

A variable is a named memory reference used to store and access data.

### Variable Naming Rules

- Must start with a letter or underscore.
- Cannot start with a number.
- Cannot contain spaces.
- Cannot use Python keywords.
- Variable names are case-sensitive.

### Dynamic Typing

Python automatically determines the data type based on the assigned value. The same variable can hold different types of values at different times.

## 4. Data Types

Data types define the kind of values stored in variables.

### 1. Numeric Types

- **int:** Stores whole numbers.
- **float:** Stores decimal numbers.
- **complex:** Stores complex numbers.

### 2. String (str)

Used to store text and characters. Strings are enclosed in single, double or triple quotes.

### 3. Boolean (bool)

Represents logical values: `True` and `False`.

### 4. List

Stores multiple values in an ordered and mutable collection. Allows duplicate values.

### 5. Tuple

Stores multiple values in an ordered and immutable collection. Allows duplicates.

### 6. Set

Stores unique values in an unordered collection. Does not allow duplicates.

### 7. Dictionary (dict)

Stores data in key-value pairs. Keys must be unique.

### 8. NoneType

Represents the absence of a value using `None`.

## 5. Type Checking and Type Conversion

**`type()`**

Identifies the data type of a variable.

**`isinstance()`**

Checks whether an object belongs to a specified data type or class.

**Type Casting**

Converts one data type into another.

Common conversion functions:

- `int()` – Converts to integer.
- `float()` – Converts to float.
- `str()` – Converts to string.
- `bool()` – Converts to Boolean.
- `list()` – Converts to list.
- `tuple()` – Converts to tuple.
- `set()` – Converts to set.

## 6. User Input and Output

**`input()`**

Accepts data from the user. The returned value is a string by default.

**`print()`**

Displays output on the screen.

## 7. Operators

- **Arithmetic:** `+`, `-`, `*`, `/`, `//`, `%`, `**`
- **Comparison:** `==`, `!=`, `>`, `<`, `>=`, `<=`
- **Logical:** `and`, `or`, `not`
- **Assignment:** `=`, `+=`, `-=`, `*=`
- **Membership:** `in`, `not in`
- **Identity:** `is`, `is not`

## 8. Comments in Python

Comments are used to explain code and are ignored during program execution.

- Single-line comments use `#`.
- Multi-line explanations can use multiple `#` lines.

## 9. Important Points

- Python is dynamically typed.
- Indentation defines code blocks.
- Strings and tuples are immutable.
- Lists, sets and dictionaries are mutable.
- Python is case-sensitive.
- User input is received as a string by default.