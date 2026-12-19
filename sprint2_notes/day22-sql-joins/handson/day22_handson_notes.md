# Day 22 (W5D2) – SQL JOINs
Task: S2-T20 | Date: 15-12-2026 | Branch: `day22-sql-joins` / `feature/join-queries`

## Plan
1. (25 min) INNER JOIN: every loan with member and book
2. (25 min) LEFT JOIN ... IS NULL: members without loans
3. (30 min) Self join: books by the same author
4. (40 min) Four-table report, save `joins.sql`

```sql
-- INNER JOIN
SELECT l.loan_id, m.name, b.title, l.loan_date
FROM loans l
JOIN members m ON m.member_id = l.member_id
JOIN books b ON b.book_id = l.book_id;

-- Members with no loans
SELECT m.name
FROM members m
LEFT JOIN loans l ON l.member_id = m.member_id
WHERE l.loan_id IS NULL;

-- Self join
SELECT a.title AS book1, b.title AS book2, a.author
FROM books a
JOIN books b ON a.author = b.author AND a.book_id < b.book_id;
```

Four-table report: if four tables are not available in `library_db`, add an `authors` (or `categories`) table so the report joins books, authors, loans and members.

## Key points
- INNER JOIN returns only matching rows; LEFT JOIN keeps all rows from the left table.
- `a.book_id < b.book_id` avoids pairing a book with itself and duplicate mirror pairs.
- Always join on keys (ON), otherwise you get a cartesian product.
