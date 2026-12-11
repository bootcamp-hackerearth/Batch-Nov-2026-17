USE library_db;

SELECT * FROM books;

SELECT title, author FROM books;

SELECT * FROM books
WHERE available_copies > 0;

SELECT * FROM books
WHERE available_copies = 0;

SELECT * FROM books
WHERE available_copies BETWEEN 2 AND 5;

SELECT * FROM books
WHERE title LIKE '%Python%';

SELECT * FROM books
ORDER BY available_copies DESC;

SELECT * FROM books
ORDER BY title ASC
LIMIT 3;

SELECT DISTINCT author FROM books;

SELECT * FROM loans
WHERE return_date IS NULL;
