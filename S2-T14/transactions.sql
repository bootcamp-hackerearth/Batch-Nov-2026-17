USE library_db;

SELECT * FROM books
WHERE book_id = 1;

SELECT * FROM loans;

START TRANSACTION;

UPDATE books
SET available_copies = available_copies - 1
WHERE book_id = 1
AND available_copies > 0;

SELECT * FROM books
WHERE book_id = 1;

INSERT INTO loans
    (book_id, member_id, loan_date)
VALUES
    (1, 999, '2026-12-11');

ROLLBACK;

SELECT * FROM books
WHERE book_id = 1;

SELECT * FROM loans;