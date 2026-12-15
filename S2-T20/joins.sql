USE library_db;

SELECT
    l.loan_id,
    m.name AS member_name,
    b.title AS book_title,
    b.author,
    l.loan_date,
    l.return_date
FROM loans AS l
INNER JOIN members AS m
    ON l.member_id = m.member_id
INNER JOIN books AS b
    ON l.book_id = b.book_id;



SELECT
    m.member_id,
    m.name,
    m.email
FROM members AS m
LEFT JOIN loans AS l
    ON m.member_id = l.member_id
WHERE l.loan_id IS NULL;



SELECT
    b1.author,
    b1.title AS first_book,
    b2.title AS second_book
FROM books AS b1
INNER JOIN books AS b2
    ON b1.author = b2.author
    AND b1.book_id < b2.book_id;