# Day 4 Notes: Control Flow (Conditionals, Loops & Comprehensions)

- Conditionals (`if` / `elif` / `else`, ternary & guard clauses): Decide which branch of code runs based on conditions using 4-space indentation, short-circuit `elif` checks, one-line ternary expressions (`x if cond else y`), and early returns (guard clauses) to handle invalid or edge cases first without deep nesting.
- `for` loops & helpers (`range()`, `enumerate()`, `zip()`, `for`/`else`): Loop directly over items in a sequence or collection rather than manual index counters—using `range()` for number sequences, `enumerate(..., start=1)` for index/rank plus item, `zip()` for parallel sequences, and `else` when no `break` occurred.
- `while` loops, `break` & `continue`: Repeat a block while a condition stays truthy (making sure the condition can eventually become false or exit), using `break` to stop the loop early and `continue` to skip the rest of the current iteration and move to the next.
- Comprehensions & generator expressions: Build lists (`[...]`), dicts (`{k: v ...}`), sets (`{...}`), or lazy generators (`(...)` / inside `sum()`, `any()`, `all()`) in a single readable expression when simple, falling back to a regular loop for multi-step logic or side effects.

## How This Fits MFG-CP-05

- Guard clauses & conditionals: Validate inputs, edge cases, and status/threshold conditions cleanly early in functions so main evaluation and alert logic stay flat and readable.
- `for` loops, `enumerate()` & `zip()`: Pair related records or series, track positions/ranks without manual counters, and iterate cleanly over collections.
- `while`, `break` & `continue`: Stop early once a condition is met (`break`), skip invalid/missing/absent items (`continue`), or handle condition-driven repetition safely.
- Comprehensions & generator expressions: Filter or transform records into lists, lookup dicts, or unique sets in one clear line, and use generator expressions with `sum()`, `any()`, or `all()` to compute totals or checks without extra intermediate lists.
  
