def retry(max_attempts):
    def decorator(func):
        def wrapper():
            for attempt in range(1, max_attempts + 1):
                print("Attempt:", attempt)

                if func():
                    print("Success")
                    return

            print("Maximum attempts reached")
        return wrapper
    return decorator

@retry(3)
def check_password():
    password = input("Enter password: ")
    return password == "python"

check_password()