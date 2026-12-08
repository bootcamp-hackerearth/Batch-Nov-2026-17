"""Nested loops, guessing game, string utilities and f-string table."""
def multiplication_table(limit: int = 5) -> list[str]:
    return [f"{n} x {m} = {n*m}" for n in range(1, limit+1) for m in range(1, 11)]

def guessing_game(secret: int, guesses: list[int]) -> tuple[bool, int]:
    for attempts, guess in enumerate(guesses, start=1):
        if guess == secret: return True, attempts
    return False, len(guesses)

def is_palindrome(value: str) -> bool:
    cleaned = "".join(ch.lower() for ch in value if ch.isalnum())
    return cleaned == cleaned[::-1]

def word_count(value: str) -> int:
    return len(value.split())

def title_case(value: str) -> str:
    return " ".join(word.capitalize() for word in value.split())

def price_table(items: list[tuple[str, float]]) -> str:
    return "\n".join(f"{name:<18} ₹{price:>8.2f}" for name, price in items)

if __name__ == "__main__":
    print("\n".join(multiplication_table(2)))
    print("Game:", guessing_game(7, [2, 4, 7]))
    print("Palindrome:", is_palindrome("Never odd or even"))
    print("Words:", word_count("predictive maintenance system"))
    print(title_case("condition monitoring system"))
    print(price_table([("Bearing", 1250), ("Sensor", 799.5)]))
