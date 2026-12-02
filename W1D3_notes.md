# Day 4 Notes: Basic Python Building Blocks

- Variable: A name (label) you give to a value so you can reuse it later, like `score = 92` or `name = "Alice"`. In Python, changing what a variable points to only moves the label—it does not change the original value object in memory.
- String (`str`): Text wrapped in quotes like `'Hello'`, `"World"`, or `"""multi-line"""`. You cannot edit a character directly inside a string, and you can format values cleanly with f-strings (`f"{name}: {score}"`) or combine lines using `"\n".join(lines)`.
- Expression: Any piece of code that produces a value when evaluated, such as `2 + 3`, `score >= 60`, `name.title()`, or `user_input or "Anonymous"`.
- Number (`int`, `float`, `Decimal`): Whole numbers like `10` (`int`), decimal numbers with floating-point approximations like `3.5` (`float`), and exact decimal numbers like `Decimal("1500.00")` used when precision matters.
- Operator: A symbol or keyword that performs an action on values, such as `+`, `-`, `*`, `/` (always gives a `float`), `//` (rounds down toward negative infinity), `%` (remainder), `and`, `or`, `not`, `==` (value equality), and `is` (same object in memory).
- Boolean (`bool`) & `None`: `True` and `False` (which also act like `1` and `0` in math) used for conditions and counts, while `None` represents "nothing" or a missing value—always checked with `is None` or `is not None`.
- Function & Docstring: A reusable block of code (`def add_score(score, scores=None):`) that takes inputs, runs logic, and optionally returns a result, paired with a docstring (`"""..."""`) explaining what it does, its inputs, and its output.

## How This Fits MFG-CP-05

- Variables & expressions: Hold inputs, thresholds, and calculated values cleanly inside pure functions instead of scattering hard-to-trace changes.
- Strings & booleans: Build clear messages/labels and check conditions or counts concisely.
- Numbers & `None`: Keep math and missing-value checks accurate so anomaly detection and evaluation logic stay predictable.
