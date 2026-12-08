def logging(func):
    def wrapper():
        print("Function called:", func.__name__)
        func()
    return wrapper

@logging
def greet():
    print("Hello!")

greet()