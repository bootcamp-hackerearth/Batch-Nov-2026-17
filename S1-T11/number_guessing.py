target = 7
attempts = 0
guess = 0

while guess != target:
    guess = int(input("Guess the number: "))
    attempts += 1

    if guess < target:
        print("Too low!")
    elif guess > target:
        print("Too high!")
    else:
        print("Correct!")

print(f"Total attempts: {attempts}")