USE s2_t14_library_practice;

-- 1
SELECT * FROM books;

-- 2
SELECT * FROM members;

-- 3
SELECT * FROM loans;

-- 4
SELECT * FROM books WHERE published_year > 1990;

-- 5
SELECT * FROM books ORDER BY published_year DESC;

-- 6
SELECT * FROM members WHERE age >= 22;

-- 7
SELECT l.loan_id, b.title, m.full_name, l.loan_date, l.due_date
FROM loans AS l
JOIN books AS b ON l.book_id = b.book_id
JOIN members AS m ON l.member_id = m.member_id;

-- 8
SELECT COUNT(*) AS total_books FROM books;

-- 9
SELECT m.member_id, m.full_name, COUNT(l.loan_id) AS total_loans
FROM members AS m
LEFT JOIN loans AS l ON m.member_id = l.member_id
GROUP BY m.member_id, m.full_name;

-- 10
SELECT m.member_id, m.full_name, COUNT(l.loan_id) AS total_loans
FROM members AS m
JOIN loans AS l ON m.member_id = l.member_id
GROUP BY m.member_id, m.full_name
HAVING COUNT(l.loan_id) >= 1;
