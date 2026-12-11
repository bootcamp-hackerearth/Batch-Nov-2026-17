USE library_db;

INSERT INTO books
    (title, author, isbn, available_copies)
VALUES
    ('Java Basics', 'Robert Martin', '9781234567894', 4),
    ('Flask Development', 'Miguel Grinberg', '9781234567895', 2),
    ('Database Systems', 'Thomas Connolly', '9781234567896', 0),
    ('Python Advanced', 'John Smith', '9781234567897', 6),
    ('Web Development', 'David Brown', '9781234567898', 3);

INSERT INTO members
    (name, email, joined_date)
VALUES
    ('Sri', 'sri@example.com', '2026-12-11'),
    ('Rahul', 'rahul@example.com', '2026-12-11'),
    ('Priya', 'priya@example.com', '2026-12-11');

INSERT INTO loans
    (book_id, member_id, loan_date, return_date)
VALUES
    (1, 2, '2026-12-10', NULL),
    (2, 1, '2026-12-10', '2026-12-11'),
    (2, 2, '2026-12-11', NULL);

SELECT * FROM books;
SELECT * FROM members;
SELECT * FROM loans;