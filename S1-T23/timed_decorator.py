import time

def timed(func):
    def wrapper():
        start = time.time()
        func()
        end = time.time()
        print(f"Execution time: {end - start:.4f} seconds")
    return wrapper

@timed
def calculate():
    total = 0
    for i in range(1, 10001):
        total += i
    print("Total:", total)

calculate()