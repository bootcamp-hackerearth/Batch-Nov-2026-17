-- Seed data for library_db. Run schema.sql first. Safe to re-run: clears the tables first.
USE library_db;
DELETE FROM loans;
DELETE FROM members;
DELETE FROM books;
ALTER TABLE loans AUTO_INCREMENT = 1;
ALTER TABLE members AUTO_INCREMENT = 1;
ALTER TABLE books AUTO_INCREMENT = 1;

INSERT INTO books (title, author, isbn, published_year, copies_available) VALUES
  ('Animal Farm',            'George Orwell',     '9780451526342', 1945, 3),
  ('Nineteen Eighty-Four',   'George Orwell',     '9780451524935', 1949, 2),
  ('Malgudi Days',           'R. K. Narayan',     '9780143039655', 1943, 1),
  ('The God of Small Things','Arundhati Roy',     '9780812979657', 1997, 2),
  ('Clean Code',             'Robert C. Martin',  '9780132350884', 2008, 4);

INSERT INTO members (name, email, joined_on) VALUES
  ('Anu',   'anu@ex.com',   '2026-01-10'),
  ('Ravi',  'ravi@ex.com',  '2026-02-15'),
  ('Meera', 'meera@ex.com', '2026-03-20'),
  ('Joel',  'joel@ex.com',  '2026-05-05');

INSERT INTO loans (book_id, member_id, loaned_on, due_on, returned_on) VALUES
  (1, 1, '2026-10-01', '2026-10-15', '2026-10-12'),
  (2, 1, '2026-11-01', '2026-11-15', NULL),
  (3, 2, '2026-11-10', '2026-11-24', NULL),
  (5, 3, '2026-12-01', '2026-12-15', NULL),
  (4, 2, '2026-09-05', '2026-09-19', '2026-09-18');
