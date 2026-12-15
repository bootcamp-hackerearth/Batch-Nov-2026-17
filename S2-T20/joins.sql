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


CREATE TABLE categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE
);

INSERT INTO categories (category_name)
VALUES
    ('Programming'),
    ('Database'),
    ('Web Development');

ALTER TABLE books
ADD COLUMN category_id INT;

ALTER TABLE books
ADD CONSTRAINT fk_book_category
FOREIGN KEY (category_id)
REFERENCES categories(category_id);

UPDATE books
SET category_id = 1
WHERE title IN (
    'Python Basics',
    'Python Advanced',
    'Java Basics'
);

UPDATE books
SET category_id = 2
WHERE title IN (
    'SQL Fundamentals',
    'Database Systems'
);

UPDATE books
SET category_id = 3
WHERE title IN (
    'Flask Development',
    'Web Development'
);


SELECT
    l.loan_id,
    m.name AS member_name,
    b.title AS book_title,
    b.author,
    c.category_name,
    l.loan_date,
    l.return_date
FROM loans AS l
INNER JOIN members AS m
    ON l.member_id = m.member_id
INNER JOIN books AS b
    ON l.book_id = b.book_id
INNER JOIN categories AS c
    ON b.category_id = c.category_id;