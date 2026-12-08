"""Calculator and grade classifier for the variables/data-types lab."""
def calculate(a: float, operator: str, b: float) -> float:
    if operator == "+": return a + b
    if operator == "-": return a - b
    if operator == "*": return a * b
    if operator == "/":
        if b == 0: raise ZeroDivisionError("Cannot divide by zero")
        return a / b
    raise ValueError("Supported operators: +, -, *, /")

def classify_grade(mark: float) -> str:
    if not 0 <= mark <= 100: raise ValueError("Mark must be between 0 and 100")
    if mark >= 90: return "A"
    elif mark >= 80: return "B"
    elif mark >= 70: return "C"
    elif mark >= 60: return "D"
    return "F"

if __name__ == "__main__":
    print("Calculator:", calculate(20, "+", 5))
    print("Grade:", classify_grade(84))
    try: print(calculate(10, "/", 0))
    except ZeroDivisionError as error: print("Handled:", error)
