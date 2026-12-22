USE s2_t20_joins_practice;

-- 1. List every loan with member and book details using INNER JOIN.
SELECT
    l.loan_id,
    m.member_id,
    m.full_name AS member_name,
    b.book_id,
    b.title AS book_title,
    l.loan_date,
    l.due_date,
    l.return_date
FROM loans AS l
INNER JOIN members AS m ON l.member_id = m.member_id
INNER JOIN books AS b ON l.book_id = b.book_id
ORDER BY l.loan_id;

-- 2. Find members without loans using LEFT JOIN and IS NULL.
SELECT
    m.member_id,
    m.full_name,
    m.email
FROM members AS m
LEFT JOIN loans AS l ON m.member_id = l.member_id
WHERE l.loan_id IS NULL
ORDER BY m.member_id;

-- 3. Find pairs of books by the same author using SELF JOIN.
SELECT
    a.author_name,
    b1.book_id AS first_book_id,
    b1.title AS first_book,
    b2.book_id AS second_book_id,
    b2.title AS second_book
FROM books AS b1
INNER JOIN books AS b2
    ON b1.author_id = b2.author_id
   AND b1.book_id < b2.book_id
INNER JOIN authors AS a ON b1.author_id = a.author_id
ORDER BY a.author_name, b1.book_id, b2.book_id;

-- 4. Four-table report joining authors, books, loans and members.
SELECT
    a.author_name,
    b.title AS book_title,
    l.loan_id,
    m.full_name AS member_name,
    l.loan_date,
    l.due_date,
    l.return_date
FROM authors AS a
INNER JOIN books AS b ON a.author_id = b.author_id
LEFT JOIN loans AS l ON b.book_id = l.book_id
LEFT JOIN members AS m ON l.member_id = m.member_id
ORDER BY a.author_name, b.title, l.loan_id;
