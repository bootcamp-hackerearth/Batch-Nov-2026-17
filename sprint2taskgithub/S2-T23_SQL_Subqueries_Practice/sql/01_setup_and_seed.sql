CREATE DATABASE IF NOT EXISTS s2_t23_subqueries_practice;
USE s2_t23_subqueries_practice;

DROP TABLE IF EXISTS loans;
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS members;
DROP TABLE IF EXISTS authors;

CREATE TABLE authors (
    author_id INT PRIMARY KEY AUTO_INCREMENT,
    author_name VARCHAR(100) NOT NULL,
    country VARCHAR(60)
);

CREATE TABLE books (
    book_id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(150) NOT NULL,
    author_id INT NOT NULL,
    FOREIGN KEY (author_id) REFERENCES authors(author_id)
);

CREATE TABLE members (
    member_id INT PRIMARY KEY AUTO_INCREMENT,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE
);

CREATE TABLE loans (
    loan_id INT PRIMARY KEY AUTO_INCREMENT,
    book_id INT NOT NULL,
    member_id INT NOT NULL,
    loan_date DATE NOT NULL,
    due_date DATE NOT NULL,
    return_date DATE NULL,
    FOREIGN KEY (book_id) REFERENCES books(book_id),
    FOREIGN KEY (member_id) REFERENCES members(member_id)
);

INSERT INTO authors (author_name, country) VALUES
('A. P. J. Abdul Kalam', 'India'),
('J. K. Rowling', 'United Kingdom'),
('Kalki Krishnamurthy', 'India');

INSERT INTO books (title, author_id) VALUES
('Wings of Fire', 1),
('Ignited Minds', 1),
('Harry Potter and the Philosopher''s Stone', 2),
('Harry Potter and the Chamber of Secrets', 2),
('Ponniyin Selvan', 3);

INSERT INTO members (full_name, email) VALUES
('Arun Kumar', 'arun@example.com'),
('Priya Ravi', 'priya@example.com'),
('Karthik S', 'karthik@example.com'),
('Meena R', 'meena@example.com');

INSERT INTO loans (book_id, member_id, loan_date, due_date, return_date) VALUES
(1, 1, '2026-12-01', '2026-12-15', '2026-12-10'),
(1, 2, '2026-12-02', '2026-12-16', '2026-12-12'),
(1, 3, '2026-12-03', '2026-12-17', NULL),
(2, 1, '2026-12-04', '2026-12-18', NULL),
(3, 2, '2026-12-05', '2026-12-19', '2026-12-15'),
(3, 3, '2026-12-06', '2026-12-20', NULL),
(4, 1, '2026-12-07', '2026-12-21', '2026-12-18'),
(5, 2, '2026-12-08', '2026-12-22', NULL);

SELECT DATABASE();
SHOW TABLES;
SELECT * FROM authors;
SELECT * FROM books;
SELECT * FROM members;
SELECT * FROM loans;
