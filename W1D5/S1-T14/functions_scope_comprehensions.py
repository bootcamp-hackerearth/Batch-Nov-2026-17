"""Function refactoring, scope examples and ten comprehension exercises."""
def add(a: float, b: float) -> float:
    """Return the sum of two values."""
    return a + b
def subtract(a: float, b: float) -> float:
    """Return the difference."""
    return a - b
def multiply(a: float, b: float) -> float:
    """Return the product."""
    return a * b
def divide(a: float, b: float) -> float:
    """Divide a by b and reject zero divisor."""
    if b == 0: raise ZeroDivisionError("b cannot be zero")
    return a / b

counter = 0
def increment_global() -> int:
    global counter
    counter += 1
    return counter

def make_counter():
    count = 0
    def increment():
        nonlocal count
        count += 1
        return count
    return increment

def comprehension_examples():
    nums = range(1, 11)
    return {
      "squares": [n*n for n in nums],
      "evens": [n for n in nums if n % 2 == 0],
      "odd_squares": [n*n for n in nums if n % 2],
      "cube_map": {n:n**3 for n in range(1,6)},
      "unique_remainders": {n%3 for n in nums},
      "upper": [s.upper() for s in ["motor","pump"]],
      "lengths": {s:len(s) for s in ["motor","bearing"]},
      "flatten": [v for row in [[1,2],[3,4]] for v in row],
      "pairs": [(a,b) for a in range(2) for b in range(2)],
      "positive": [n for n in [-2,-1,0,1,2] if n > 0],
    }

if __name__ == "__main__":
    print(add(4,5), subtract(8,3), multiply(3,4), divide(8,2))
    print("global:", increment_global())
    c = make_counter(); print("nonlocal:", c(), c())
    print(comprehension_examples())
