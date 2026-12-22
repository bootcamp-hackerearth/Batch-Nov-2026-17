USE s2_t23_subqueries_practice;

-- 1. Find books borrowed more than the average number of loans per book.
SELECT
    b.book_id,
    b.title,
    COUNT(l.loan_id) AS times_borrowed
FROM books AS b
INNER JOIN loans AS l ON b.book_id = l.book_id
GROUP BY b.book_id, b.title
HAVING COUNT(l.loan_id) > (
    SELECT AVG(book_loan_count)
    FROM (
        SELECT COUNT(*) AS book_loan_count
        FROM loans
        GROUP BY book_id
    ) AS loan_counts
);

-- 2. Find members who currently have an active loan.
SELECT
    m.member_id,
    m.full_name,
    m.email
FROM members AS m
WHERE EXISTS (
    SELECT 1
    FROM loans AS l
    WHERE l.member_id = m.member_id
      AND l.return_date IS NULL
);

-- 3. Find each member's latest loan using a correlated subquery.
SELECT
    m.member_id,
    m.full_name,
    l.loan_id,
    l.book_id,
    l.loan_date,
    l.due_date,
    l.return_date
FROM members AS m
INNER JOIN loans AS l ON l.member_id = m.member_id
WHERE l.loan_date = (
    SELECT MAX(l2.loan_date)
    FROM loans AS l2
    WHERE l2.member_id = m.member_id
)
ORDER BY m.member_id;

-- 4. CTE report 1: loan count by book, including books with zero loans.
WITH book_loan_summary AS (
    SELECT
        b.book_id,
        b.title,
        COUNT(l.loan_id) AS total_loans
    FROM books AS b
    LEFT JOIN loans AS l ON b.book_id = l.book_id
    GROUP BY b.book_id, b.title
)
SELECT book_id, title, total_loans
FROM book_loan_summary
ORDER BY total_loans DESC, title;

-- 5. CTE report 2: active loan details by member.
WITH active_loans AS (
    SELECT
        l.loan_id,
        l.member_id,
        l.book_id,
        l.loan_date,
        l.due_date
    FROM loans AS l
    WHERE l.return_date IS NULL
)
SELECT
    m.full_name,
    b.title AS book_title,
    al.loan_id,
    al.loan_date,
    al.due_date
FROM active_loans AS al
INNER JOIN members AS m ON al.member_id = m.member_id
INNER JOIN books AS b ON al.book_id = b.book_id
ORDER BY m.full_name, al.loan_date;
