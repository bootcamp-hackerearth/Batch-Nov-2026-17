def add(a: float, b: float) -> float:
    """Return the sum of two numbers."""
    return a + b

def calculator(a: float, operator: str, b: float) -> float:
    """Perform one of the four basic arithmetic operations."""
    if operator == "+": return a+b
    if operator == "-": return a-b
    if operator == "*": return a*b
    if operator == "/":
        if b == 0: raise ZeroDivisionError("Division by zero")
        return a/b
    raise ValueError("Unknown operator")

def scope_demo():
    global_count = 10
    def local_change():
        local_count = 5
        return local_count
    def nonlocal_demo():
        count = 0
        def increment():
            nonlocal count
            count += 1
        increment()
        return count
    return global_count, local_change(), nonlocal_demo()

def comprehension_examples(numbers):
    return {
        "squares": [n*n for n in numbers],
        "evens": [n for n in numbers if n % 2 == 0],
        "square_map": {n:n*n for n in numbers},
        "unique_remainders": {n % 3 for n in numbers},
        "labels": ["even" if n % 2 == 0 else "odd" for n in numbers],
    }

if __name__ == "__main__":
    print(calculator(12, "/", 3))
    print(scope_demo())
    print(comprehension_examples(range(1, 11)))
