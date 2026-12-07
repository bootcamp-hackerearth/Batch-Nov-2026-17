text = input("Enter a string: ")

if text.lower() == text.lower()[::-1]:
    print("Palindrome")
else:
    print("Not a palindrome")

words = text.split()
print(f"Word count: {len(words)}")

def title_case(text):
    return text.title()

print(f"Title case: {title_case(text)}")