# Day 23 (W5D3) – Subqueries & Correlated Subqueries
Task: S2-T23 | Date: 16-12-2026 | Branch: `day23-subqueries` / `feature/subquery-queries`

## Plan
1. (25 min) Books borrowed more than average (scalar subquery)
2. (30 min) Members with an active loan (EXISTS)
3. (30 min) Each member's latest loan (correlated subquery)
4. (35 min) Rewrite two reports with WITH, save `subqueries.sql`

```sql
-- Borrowed more than average
SELECT b.title, COUNT(*) AS times_borrowed
FROM books b JOIN loans l ON l.book_id = b.book_id
GROUP BY b.book_id, b.title
HAVING COUNT(*) > (
  SELECT AVG(cnt) FROM (SELECT COUNT(*) cnt FROM loans GROUP BY book_id) t
);

-- Active loan (EXISTS)
SELECT m.name FROM members m
WHERE EXISTS (
  SELECT 1 FROM loans l
  WHERE l.member_id = m.member_id AND l.return_date IS NULL
);

-- Latest loan per member (correlated)
SELECT l.* FROM loans l
WHERE l.loan_date = (
  SELECT MAX(l2.loan_date) FROM loans l2 WHERE l2.member_id = l.member_id
);

-- CTE version
WITH book_counts AS (
  SELECT book_id, COUNT(*) AS cnt FROM loans GROUP BY book_id
)
SELECT b.title, bc.cnt
FROM book_counts bc JOIN books b ON b.book_id = bc.book_id
WHERE bc.cnt > (SELECT AVG(cnt) FROM book_counts);
```

## Key points
- A scalar subquery returns one value; EXISTS returns true/false.
- A correlated subquery references the outer query and runs per outer row.
- CTEs (WITH) make long queries readable and reusable (MySQL 8+).
