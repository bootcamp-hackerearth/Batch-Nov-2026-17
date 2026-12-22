USE s2_t17_aggregates_practice;

-- Q1: Count all books.
SELECT COUNT(*) AS total_books FROM books;

-- Q2: Count all members.
SELECT COUNT(*) AS total_members FROM members;

-- Q3: Count total, returned and not-returned loans.
SELECT COUNT(*) AS total_loans,
       SUM(CASE WHEN return_date IS NOT NULL THEN 1 ELSE 0 END) AS returned_loans,
       SUM(CASE WHEN return_date IS NULL THEN 1 ELSE 0 END) AS not_returned_loans
FROM loans;

-- Q4: Average, minimum and maximum loan duration in days.
SELECT ROUND(AVG(DATEDIFF(COALESCE(return_date,CURDATE()),loan_date)),2) AS average_days,
       MIN(DATEDIFF(COALESCE(return_date,CURDATE()),loan_date)) AS minimum_days,
       MAX(DATEDIFF(COALESCE(return_date,CURDATE()),loan_date)) AS maximum_days
FROM loans;

-- Q5: Group books by author and count books for each author.
SELECT a.author_name, COUNT(b.book_id) AS books_written
FROM authors a LEFT JOIN books b ON b.author_id=a.author_id
GROUP BY a.author_id,a.author_name
ORDER BY books_written DESC;

-- Q6: Find authors who have written more than one book (HAVING).
SELECT a.author_name, COUNT(b.book_id) AS books_written
FROM authors a JOIN books b ON b.author_id=a.author_id
GROUP BY a.author_id,a.author_name
HAVING COUNT(b.book_id)>1;

-- Q7: Group loans by member and count each member's loans.
SELECT m.member_name, COUNT(l.loan_id) AS total_loans
FROM members m LEFT JOIN loans l ON l.member_id=m.member_id
GROUP BY m.member_id,m.member_name
ORDER BY total_loans DESC;

-- Q8: Find members with at least two loans (HAVING).
SELECT m.member_name, COUNT(l.loan_id) AS total_loans
FROM members m JOIN loans l ON l.member_id=m.member_id
GROUP BY m.member_id,m.member_name
HAVING COUNT(l.loan_id)>=2;

-- Q9: Classify every loan using CASE.
SELECT loan_id,member_id,book_id,loan_date,due_date,return_date,
       CASE WHEN return_date IS NOT NULL THEN 'Returned'
            WHEN due_date>=CURDATE() THEN 'On Time'
            ELSE 'Overdue' END AS loan_status
FROM loans ORDER BY loan_id;

-- Q10: Count loans in each CASE status group.
SELECT CASE WHEN return_date IS NOT NULL THEN 'Returned'
            WHEN due_date>=CURDATE() THEN 'On Time'
            ELSE 'Overdue' END AS loan_status,
       COUNT(*) AS loan_count
FROM loans
GROUP BY CASE WHEN return_date IS NOT NULL THEN 'Returned'
              WHEN due_date>=CURDATE() THEN 'On Time'
              ELSE 'Overdue' END
ORDER BY loan_status;
