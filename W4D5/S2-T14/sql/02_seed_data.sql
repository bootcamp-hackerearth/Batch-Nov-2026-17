USE s2_t14_library_practice;

INSERT INTO books (title, isbn, published_year) VALUES
('The Alchemist', '9780061122415', 1988),
('Wings of Fire', '9788173711466', 1999),
('The Guide', '9780143039648', 1958),
('Ponniyin Selvan', '9788190590001', 1955);

INSERT INTO members (full_name, email, age) VALUES
('Arun Kumar', 'arun.s2t14@example.com', 22),
('Priya Ravi', 'priya.s2t14@example.com', 24),
('Karthik S', 'karthik.s2t14@example.com', 21),
('Meena R', 'meena.s2t14@example.com', 23);

INSERT INTO loans (book_id, member_id, loan_date, due_date, return_date) VALUES
(1, 1, '2026-12-01', '2026-12-15', NULL),
(2, 2, '2026-12-02', '2026-12-16', NULL),
(3, 3, '2026-12-03', '2026-12-17', '2026-12-10');

SELECT * FROM books;
SELECT * FROM members;
SELECT * FROM loans;
