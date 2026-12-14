USE library_db;

-- 1. All books
SELECT * FROM books;
-- 2. Columns with an alias
SELECT title AS book, published_year AS year FROM books;
-- 3. Distinct authors
SELECT DISTINCT author FROM books;
-- 4. WHERE with a range
SELECT title, published_year FROM books WHERE published_year BETWEEN 1940 AND 1999;
-- 5. LIKE pattern
SELECT title FROM books WHERE title LIKE 'The%';
-- 6. NULL check: loans not yet returned
SELECT id, book_id, member_id, due_on FROM loans WHERE returned_on IS NULL;
-- 7. Overdue loans (AND with two conditions)
SELECT id, book_id, member_id, due_on FROM loans WHERE returned_on IS NULL AND due_on < CURDATE();
-- 8. ORDER BY with LIMIT: three newest books
SELECT title, published_year FROM books ORDER BY published_year DESC LIMIT 3;
-- 9. Pagination: page 2 with 2 books per page, OFFSET = (page - 1) * per_page
SELECT id, title FROM books ORDER BY id LIMIT 2 OFFSET 2;
-- 10. JOIN (Day 21 preview): who has which book out
SELECT m.name AS member, b.title AS book, l.due_on
FROM loans l
JOIN members m ON m.id = l.member_id
JOIN books b ON b.id = l.book_id
WHERE l.returned_on IS NULL
ORDER BY l.due_on;
