-- Run after schema.sql. Run statements ONE AT A TIME; those marked FAILS should error.
USE library_db;

-- Valid rows first
INSERT INTO books (title, author, isbn, published_year) VALUES ('Animal Farm', 'George Orwell', '9780451526342', 1945);
INSERT INTO members (name, email) VALUES ('Anu', 'anu@ex.com');
INSERT INTO loans (book_id, member_id, loaned_on, due_on) VALUES (1, 1, '2026-12-11', '2026-12-25');

-- FAILS: duplicate isbn
INSERT INTO books (title, author, isbn, published_year) VALUES ('Copy', 'X', '9780451526342', 1945);
-- FAILS: duplicate email
INSERT INTO members (name, email) VALUES ('Another', 'anu@ex.com');
-- FAILS: year out of range
INSERT INTO books (title, author, isbn, published_year) VALUES ('Old', 'X', '1111111111111', 1200);
-- FAILS: negative copies
INSERT INTO books (title, author, isbn, published_year, copies_available) VALUES ('Neg', 'X', '2222222222222', 2000, -1);
-- FAILS: due date before loan date
INSERT INTO loans (book_id, member_id, loaned_on, due_on) VALUES (1, 1, '2026-12-11', '2026-12-01');
-- FAILS: book does not exist (foreign key)
INSERT INTO loans (book_id, member_id, loaned_on, due_on) VALUES (999, 1, '2026-12-11', '2026-12-25');
