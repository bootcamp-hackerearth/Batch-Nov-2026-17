# Day 21 (W5D1) – SQL Aggregates & Grouping
Task: S2-T17 | Date: 14-12-2026 | Branch: `day21-sql-aggregates` / `feature/aggregate-queries`

## Plan
1. (30 min) Count books and members, loan statistics
2. (30 min) GROUP BY author, members by loan count with HAVING
3. (40 min) CASE to classify loans
4. (20 min) 10 documented queries in `aggregates.sql`

```sql
-- Totals
SELECT COUNT(*) AS total_books FROM books;
SELECT COUNT(*) AS total_members FROM members;
SELECT COUNT(*) total_loans, MIN(loan_date) first_loan, MAX(loan_date) last_loan FROM loans;

-- Books per author
SELECT author, COUNT(*) AS titles, SUM(copies) AS total_copies
FROM books GROUP BY author;

-- Members with 2+ loans
SELECT member_id, COUNT(*) AS loan_count
FROM loans GROUP BY member_id HAVING COUNT(*) >= 2;

-- Loan status
SELECT loan_id,
  CASE
    WHEN return_date IS NOT NULL AND return_date <= due_date THEN 'Returned on time'
    WHEN return_date IS NOT NULL THEN 'Returned late'
    WHEN CURDATE() > due_date THEN 'Overdue'
    ELSE 'On loan'
  END AS status
FROM loans;
```

## Key points
- Aggregates: COUNT, SUM, AVG, MIN, MAX.
- WHERE filters rows before grouping; HAVING filters groups after.
- Every non-aggregated SELECT column must be in GROUP BY.
- Add more seed loans so the grouping results are meaningful.
