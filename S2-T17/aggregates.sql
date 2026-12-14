USE library_db;

SELECT COUNT(*) AS total_books
FROM books;

SELECT COUNT(*) AS total_members
FROM members;

SELECT COUNT(*) AS total_loans
FROM loans;

SELECT SUM(available_copies) AS total_available_copies
FROM books;

SELECT AVG(available_copies) AS average_copies
FROM books;


SELECT
    MIN(available_copies) AS minimum_copies,
    MAX(available_copies) AS maximum_copies
FROM books;


SELECT
    COUNT(return_date) AS returned_loans,
    COUNT(*) - COUNT(return_date) AS active_loans
FROM loans;


SELECT
    author,
    COUNT(*) AS total_books
FROM books
GROUP BY author;


SELECT
    member_id,
    COUNT(*) AS total_loans
FROM loans
GROUP BY member_id
HAVING COUNT(*) > 1;

SELECT
    loan_id,
    book_id,
    member_id,
    loan_date,
    return_date,
    DATE_ADD(loan_date, INTERVAL 14 DAY) AS due_date,
    CASE
        WHEN return_date IS NOT NULL THEN 'Returned'
        WHEN CURDATE() >
             DATE_ADD(loan_date, INTERVAL 14 DAY)
             THEN 'Overdue'
        ELSE 'On Time'
    END AS loan_status
FROM loans;
