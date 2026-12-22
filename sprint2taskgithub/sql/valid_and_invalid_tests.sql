-- S2-T11: Valid and invalid data tests
USE library_db;

-- 1. Run these valid sample inserts first.
INSERT INTO books (title, isbn, published_year)
VALUES
('The Alchemist', '9780061122415', 1988),
('Wings of Fire', '9788173711466', 1999);

INSERT INTO members (full_name, email, age)
VALUES
('Arun Kumar', 'arun@example.com', 22),
('Priya Ravi', 'priya@example.com', 24);

INSERT INTO loans (book_id, member_id, loan_date, due_date)
VALUES
(1, 1, '2026-12-13', '2026-12-27'),
(2, 2, '2026-12-13', '2026-12-27');

-- 2. Verify valid records.
SELECT * FROM books;
SELECT * FROM members;
SELECT * FROM loans;

-- 3. INVALID TESTS: uncomment and run ONE statement at a time.
-- A) Duplicate ISBN (UNIQUE violation):
-- INSERT INTO books (title, isbn, published_year)
-- VALUES ('Duplicate ISBN Book', '9780061122415', 2000);

-- B) Duplicate email (UNIQUE violation):
-- INSERT INTO members (full_name, email, age)
-- VALUES ('Another Member', 'arun@example.com', 23);

-- C) Invalid publication year (CHECK violation):
-- INSERT INTO books (title, isbn, published_year)
-- VALUES ('Future Book', '9780000000001', 2200);

-- D) Member under 18 (CHECK violation):
-- INSERT INTO members (full_name, email, age)
-- VALUES ('Young Member', 'young@example.com', 15);

-- E) Non-existing book_id (FOREIGN KEY violation):
-- INSERT INTO loans (book_id, member_id, loan_date, due_date)
-- VALUES (999, 1, '2026-12-13', '2026-12-27');

-- 4. Final verification.
SHOW TABLES;
DESCRIBE books;
DESCRIBE members;
DESCRIBE loans;
