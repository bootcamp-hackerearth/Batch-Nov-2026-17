def local_example():
    x = 10
    print("Local value:", x)

local_example()

count = 20

def global_example():
    global count
    count = 30

global_example()
print("Global value:", count)

def outer():
    number = 40

    def inner():
        nonlocal number
        number = 50

    inner()
    print("Nonlocal value:", number)

outer()