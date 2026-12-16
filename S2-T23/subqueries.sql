SELECT
    b.book_id,
    b.title,
    COUNT(l.loan_id) AS borrow_count
FROM books AS b
LEFT JOIN loans AS l
    ON b.book_id = l.book_id
GROUP BY b.book_id, b.title
HAVING COUNT(l.loan_id) > (
    SELECT
        (SELECT COUNT(*) FROM loans)
        /
        (SELECT COUNT(*) FROM books)
);



SELECT
    m.member_id,
    m.name,
    m.email
FROM members AS m
WHERE EXISTS (
    SELECT 1
    FROM loans AS l
    WHERE l.member_id = m.member_id
      AND l.return_date IS NULL
);


SELECT
    m.member_id,
    m.name AS member_name,
    b.title AS book_title,
    l.loan_date,
    l.return_date
FROM loans AS l
INNER JOIN members AS m
    ON l.member_id = m.member_id
INNER JOIN books AS b
    ON l.book_id = b.book_id
WHERE l.loan_date = (
    SELECT MAX(l2.loan_date)
    FROM loans AS l2
    WHERE l2.member_id = l.member_id
);


WITH book_counts AS (
    SELECT
        b.book_id,
        b.title,
        COUNT(l.loan_id) AS borrow_count
    FROM books AS b
    LEFT JOIN loans AS l
        ON b.book_id = l.book_id
    GROUP BY b.book_id, b.title
)
SELECT
    book_id,
    title,
    borrow_count
FROM book_counts
WHERE borrow_count > (
    SELECT AVG(borrow_count)
    FROM book_counts
);


WITH latest_loans AS (
    SELECT
        member_id,
        MAX(loan_date) AS latest_date
    FROM loans
    GROUP BY member_id
)
SELECT
    m.member_id,
    m.name AS member_name,
    b.title AS book_title,
    l.loan_date,
    l.return_date
FROM latest_loans AS ll
INNER JOIN loans AS l
    ON ll.member_id = l.member_id
    AND ll.latest_date = l.loan_date
INNER JOIN members AS m
    ON l.member_id = m.member_id
INNER JOIN books AS b
    ON l.book_id = b.book_id;