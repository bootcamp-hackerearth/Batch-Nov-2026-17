def calculate(a: float, b: float, operator: str) -> float:
    if operator == "+":
        return a + b
    elif operator == "-":
        return a - b
    elif operator == "*":
        return a * b
    elif operator == "/":
        return a / b
    else:
        raise ValueError("Invalid operator")


def main():
    try:
        a = float(input("Enter first number: "))
        b = float(input("Enter second number: "))
        operator = input("Enter operator: ")

        result = calculate(a, b, operator)

    except ValueError as error:
        print("Invalid input:", error)

    except ZeroDivisionError:
        print("Cannot divide by zero")

    else:
        print("Result:", result)

    finally:
        print("Calculation completed")


if __name__ == "__main__":
    main()