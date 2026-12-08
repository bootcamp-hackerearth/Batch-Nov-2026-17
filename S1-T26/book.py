class Book:
    book_count = 0

    def __init__(self, title, author, year):
        self.title = title
        self.author = author
        self.year = year
        Book.book_count += 1

    def display(self):
        print(f"{self.title} - {self.author} ({self.year})")

    @classmethod
    def from_string(cls, book_string):
        title, author, year = book_string.split(",")
        return cls(title, author, int(year))

    @staticmethod
    def is_valid_year(year):
        return 0 < year <= 2026


book1 = Book("The Hunger Games", "Suzanne Collins", 2008)
book2 = Book("Catching Fire", "Suzanne Collins", 2009)
book3 = Book("Mockingjay", "Suzanne Collins", 2010)

book4 = Book.from_string(
    "Harry Potter and the Philosopher's Stone,J.K. Rowling,1997"
)

book5 = Book.from_string(
    "Harry Potter and the Chamber of Secrets,J.K. Rowling,1998"
)

book1.display()
book2.display()
book3.display()
book4.display()
book5.display()

print("Total books:", Book.book_count)
print("Valid year:", Book.is_valid_year(2008))
print("Valid year:", Book.is_valid_year(2030))

assert Book.book_count == 5
assert book1.title == "The Hunger Games"
assert book4.year == 1997
assert Book.is_valid_year(2008) == True
assert Book.is_valid_year(2030) == False

print("All Book checks passed")