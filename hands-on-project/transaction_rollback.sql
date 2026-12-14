USE library_db;

-- Step 1: snapshot BEFORE
SELECT COUNT(*) AS loans_before FROM loans;
SELECT id, title, copies_available FROM books WHERE id = 5;
CHECKSUM TABLE books, loans, members;

-- Step 2: loan transaction with a forced error
START TRANSACTION;
INSERT INTO loans (book_id, member_id, loaned_on, due_on) VALUES (5, 4, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 14 DAY));
UPDATE books SET copies_available = copies_available - 1 WHERE id = 5;
SELECT COUNT(*) AS loans_inside_transaction FROM loans;                  -- one more row, visible only to you
SELECT copies_available AS copies_inside_transaction FROM books WHERE id = 5;
-- Forced error: member 999 does not exist, so the foreign key rejects this
INSERT INTO loans (book_id, member_id, loaned_on, due_on) VALUES (5, 999, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 14 DAY));
ROLLBACK;

-- Step 3: verify AFTER (must match Step 1)
SELECT COUNT(*) AS loans_after FROM loans;
SELECT id, title, copies_available FROM books WHERE id = 5;
CHECKSUM TABLE books, loans, members;
