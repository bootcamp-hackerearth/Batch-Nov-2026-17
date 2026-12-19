# Day 20 (W4D5) – SQL DML, Queries & Transactions
Task: S2-T14 | Date: 11-12-2026 | Branch: `day20-sql-dml-transactions` / `feature/seed-queries`

## Plan
1. (25 min) Seed data into all tables
2. (35 min) 10 SELECT queries in `queries.sql`
3. (30 min) Loan transaction, rollback after a forced error
4. (30 min) Verify data unchanged

## Seed (example)
```sql
INSERT INTO books (title, author, isbn, copies) VALUES
 ('Clean Code','Robert Martin','111',3),
 ('Refactoring','Martin Fowler','222',2),
 ('Patterns','Martin Fowler','333',1);
INSERT INTO members (name, email, joined_on) VALUES
 ('Asha','asha@x.com','2026-01-10'),
 ('Ravi','ravi@x.com','2026-02-15');
INSERT INTO loans (book_id, member_id, loan_date, due_date)
VALUES (1,1,'2026-11-01','2026-11-15');
```

## Query ideas for queries.sql
All books; books by author; books with copies > 1; members joined after a date; loans not yet returned; overdue loans; ORDER BY title; LIMIT 3; LIKE search on title; UPDATE and DELETE with WHERE. Add a comment above each query.

## Transaction + rollback
```sql
START TRANSACTION;
INSERT INTO loans (book_id, member_id, loan_date, due_date)
VALUES (2,2,CURDATE(),DATE_ADD(CURDATE(), INTERVAL 14 DAY));
UPDATE books SET copies = copies - 1 WHERE book_id = 2;
-- forced error: violates CHECK or FK
INSERT INTO loans (book_id, member_id, loan_date, due_date)
VALUES (999,1,CURDATE(),CURDATE());
ROLLBACK;
```

## Key points
- Transactions are all-or-nothing (ACID). COMMIT saves, ROLLBACK undoes.
- Always use WHERE with UPDATE/DELETE.

## Verify
Row counts and `copies` for book 2 are identical before and after the rollback.
