"""S1-T26 | Day 9 hands-on: a Book class with class attribute, classmethod, staticmethod."""


class Book:
    count = 0                                  # class attribute shared by all books

    def __init__(self, title: str, author: str, year: int):
        self.title = title                     # instance attributes
        self.author = author
        self.year = year
        Book.count += 1

    @classmethod
    def from_string(cls, text: str) -> "Book":
        """Build a Book from 'Title|Author|Year'."""
        title, author, year = text.split("|")
        return cls(title.strip(), author.strip(), int(year))

    @staticmethod
    def is_valid_isbn(isbn: str) -> bool:
        digits = isbn.replace("-", "")
        return digits.isdigit() and len(digits) in (10, 13)

    def age(self, current_year: int = 2026) -> int:
        return current_year - self.year

    def __str__(self) -> str:
        return f"{self.title} by {self.author} ({self.year})"


if __name__ == "__main__":
    b1 = Book("Clean Code", "Robert Martin", 2008)
    b2 = Book.from_string("Fluent Python | Luciano Ramalho | 2015")
    print(b1)
    print(b2, "| age:", b2.age())
    print("books created:", Book.count)
    print(Book.is_valid_isbn("978-0-13-235088-4"), Book.is_valid_isbn("abc"))
