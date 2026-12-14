-- aggregates.sql: aggregate queries for library_db
-- Run schema.sql and seed.sql first. Results depend on today's date where CURDATE() is used.
USE library_db;

-- 1. Count books
-- Purpose: how many book records exist.
SELECT COUNT(*) AS total_books FROM books;

-- 2. Count members
-- Purpose: how many members have joined.
SELECT COUNT(*) AS total_members FROM members;

-- 3. Loan statistics
-- Purpose: total loans, how many are back or still out, and the average loan period in days.
-- COUNT(returned_on) counts only non-NULL values, so it equals the returned loans.
SELECT COUNT(*)                          AS total_loans,
       COUNT(returned_on)                AS returned_loans,
       COUNT(*) - COUNT(returned_on)     AS open_loans,
       AVG(DATEDIFF(due_on, loaned_on))  AS avg_loan_period_days,
       MIN(loaned_on)                    AS first_loan,
       MAX(loaned_on)                    AS latest_loan
FROM loans;

-- 4. Stock statistics
-- Purpose: copies on the shelf across all books.
SELECT SUM(copies_available) AS total_copies,
       AVG(copies_available) AS avg_copies_per_book,
       MAX(copies_available) AS most_copies
FROM books;

-- 5. Books per author
-- Purpose: GROUP BY collapses rows to one row per author.
SELECT author, COUNT(*) AS books_written
FROM books
GROUP BY author
ORDER BY books_written DESC, author;

-- 6. Authors with more than one book
-- Purpose: HAVING filters groups after counting (WHERE filters rows before grouping).
SELECT author, COUNT(*) AS books_written
FROM books
GROUP BY author
HAVING COUNT(*) > 1;

-- 7. Loan count per member
-- Purpose: LEFT JOIN keeps members with zero loans. Counting l.id (not *) gives 0 for them.
SELECT m.name, COUNT(l.id) AS loan_count
FROM members m
LEFT JOIN loans l ON l.member_id = m.id
GROUP BY m.id, m.name
ORDER BY loan_count DESC, m.name;

-- 8. Frequent borrowers
-- Purpose: members with at least 2 loans, using HAVING on the group count.
SELECT m.name, COUNT(l.id) AS loan_count
FROM members m
JOIN loans l ON l.member_id = m.id
GROUP BY m.id, m.name
HAVING COUNT(l.id) >= 2
ORDER BY loan_count DESC;

-- 9. Classify every loan with CASE
-- Purpose: returned = has a return date; overdue = still out past its due date; otherwise on time.
SELECT l.id, m.name AS member, b.title AS book, l.due_on,
       CASE
         WHEN l.returned_on IS NOT NULL THEN 'returned'
         WHEN l.due_on < CURDATE()      THEN 'overdue'
         ELSE 'on time'
       END AS loan_status
FROM loans l
JOIN members m ON m.id = l.member_id
JOIN books b ON b.id = l.book_id
ORDER BY l.id;

-- 10. Loans per status
-- Purpose: combine CASE with GROUP BY to count each category.
SELECT CASE
         WHEN returned_on IS NOT NULL THEN 'returned'
         WHEN due_on < CURDATE()      THEN 'overdue'
         ELSE 'on time'
       END AS loan_status,
       COUNT(*) AS loans
FROM loans
GROUP BY loan_status
ORDER BY loans DESC;
