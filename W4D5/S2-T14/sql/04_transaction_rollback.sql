USE s2_t14_library_practice;

-- PART A: Run first. Note the loan count.
SELECT COUNT(*) AS loan_count_before FROM loans;
SELECT * FROM loans ORDER BY loan_id;

-- PART B: Run START TRANSACTION and this valid INSERT.
START TRANSACTION;
INSERT INTO loans (book_id, member_id, loan_date, due_date, return_date)
VALUES (4, 4, '2026-12-05', '2026-12-19', NULL);

-- PART C: Run this statement separately to force a foreign-key error.
-- Expected: error because book_id 9999 does not exist.
INSERT INTO loans (book_id, member_id, loan_date, due_date, return_date)
VALUES (9999, 1, '2026-12-06', '2026-12-20', NULL);

-- PART D: Execute explicitly after observing the error.
ROLLBACK;

-- PART E: Run after ROLLBACK. Count should match Part A.
SELECT COUNT(*) AS loan_count_after_rollback FROM loans;
SELECT * FROM loans ORDER BY loan_id;
