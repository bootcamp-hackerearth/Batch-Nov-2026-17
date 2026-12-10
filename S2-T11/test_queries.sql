USE library_db;

INSERT INTO books
    (title, author, isbn, available_copies)
VALUES
    ('Python Basics', 'John Smith', '9781234567890', 5),
    ('SQL Fundamentals', 'David Brown', '9781234567891', 3);

INSERT INTO members
    (name, email, joined_date)
VALUES
    ('Ananya', 'ananya@example.com', '2026-12-10'),
    ('Meera', 'meera@example.com', '2026-12-10');

INSERT INTO loans
    (book_id, member_id, loan_date)
VALUES
    (1, 1, '2026-12-10');

SELECT * FROM books;
SELECT * FROM members;
SELECT * FROM loans;