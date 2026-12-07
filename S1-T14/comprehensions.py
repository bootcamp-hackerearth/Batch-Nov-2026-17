numbers = [x for x in range(1, 11)]
print("1.", numbers)

squares = [x ** 2 for x in numbers]
print("2.", squares)

cubes = [x ** 3 for x in numbers]
print("3.", cubes)

even = [x for x in numbers if x % 2 == 0]
print("4.", even)

odd = [x for x in numbers if x % 2 != 0]
print("5.", odd)

words = ["python", "java", "html"]
uppercase = [word.upper() for word in words]
print("6.", uppercase)

lengths = [len(word) for word in words]
print("7.", lengths)

values = [1, 2, 2, 3, 3, 4]
unique = {x for x in values}
print("8.", unique)

square_dict = {x: x ** 2 for x in range(1, 6)}
print("9.", square_dict)

result = ["Even" if x % 2 == 0 else "Odd" for x in numbers]
print("10.", result)