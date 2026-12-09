def multiplication_tables(limit=5):
    for number in range(1, limit+1):
        for multiplier in range(1, 11):
            print(f"{number} x {multiplier} = {number*multiplier}")
        print()

def guess_number(secret=7):
    attempts = 0
    while True:
        guess = int(input("Guess the number (1-10): "))
        attempts += 1
        if guess == secret:
            print(f"Correct in {attempts} attempts!")
            return attempts
        print("Too low" if guess < secret else "Too high")

def is_palindrome(value: str) -> bool:
    cleaned = "".join(ch.lower() for ch in value if ch.isalnum())
    return cleaned == cleaned[::-1]

def word_count(sentence: str) -> int:
    return len(sentence.split())

def title_case(sentence: str) -> str:
    return " ".join(word.capitalize() for word in sentence.split())

def format_price_table(items):
    for name, price in items:
        print(f"{name:<20} ₹{price:>10,.2f}")

if __name__ == "__main__":
    print("Palindrome:", is_palindrome("Madam"))
    print("Word count:", word_count("Predictive maintenance project"))
    print(title_case("predictive maintenance project"))
    format_price_table([("Bearing", 1250), ("Motor", 18500.5)])
