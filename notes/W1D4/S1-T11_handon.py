"""S1-T11 | Day 4 hands-on: nested loops, number-guessing game, string handling."""


def multiplication_table(n: int) -> None:
    """Print an n x n multiplication table using nested loops."""
    for row in range(1, n + 1):
        print(" ".join(f"{row * col:3}" for col in range(1, n + 1)))


def play(secret: int, guesses: list) -> int:
    """Run the guessing game against a list of guesses; return the attempt count (0 if never found)."""
    for attempts, guess in enumerate(guesses, start=1):
        if guess == secret:
            return attempts
        print("Too low" if guess < secret else "Too high")
    return 0


def play_interactive(secret: int = 7, max_attempts: int = 5) -> None:
    for attempt in range(1, max_attempts + 1):
        guess = int(input(f"Attempt {attempt}/{max_attempts}, guess 1-10: "))
        if guess == secret:
            print(f"Correct in {attempt} attempts!")
            return
        print("Too low" if guess < secret else "Too high")
    print("Out of attempts, the number was", secret)


# --- string handling ---------------------------------------------------------
def clean_sensor_id(raw: str) -> str:
    """'  vib-01 ' -> 'VIB-01'."""
    return raw.strip().upper()


def count_vowels(text: str) -> int:
    return sum(1 for ch in text.lower() if ch in "aeiou")


def is_palindrome(text: str) -> bool:
    cleaned = "".join(ch for ch in text.lower() if ch.isalnum())
    return cleaned == cleaned[::-1]


def reverse_words(sentence: str) -> str:
    return " ".join(sentence.split()[::-1])


if __name__ == "__main__":
    multiplication_table(5)
    print("attempts:", play(7, [3, 9, 7]))
    print(clean_sensor_id("  vib-01 "))
    print(count_vowels("Condition Monitoring"))
    print(is_palindrome("A man, a plan, a canal: Panama"))
    print(reverse_words("bearing temperature rising"))
