def calculator():
    operations = {"+": lambda a,b:a+b, "-":lambda a,b:a-b,
                  "*":lambda a,b:a*b, "/":lambda a,b:a/b}
    a = float(input("First number: "))
    op = input("Operation (+ - * /): ").strip()
    b = float(input("Second number: "))
    if op not in operations:
        raise ValueError("Unsupported operation")
    if op == "/" and b == 0:
        raise ZeroDivisionError("Cannot divide by zero")
    print("Result:", operations[op](a,b))

def grade_classifier(mark: float) -> str:
    if not 0 <= mark <= 100:
        raise ValueError("Mark must be between 0 and 100")
    if mark >= 90: return "A"
    elif mark >= 80: return "B"
    elif mark >= 70: return "C"
    elif mark >= 60: return "D"
    else: return "Needs improvement"

if __name__ == "__main__":
    print("Grade:", grade_classifier(float(input("Enter mark: "))))
