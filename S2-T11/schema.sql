CREATE DATABASE IF NOT EXISTS library_db;
USE library_db;

CREATE TABLE books (
    book_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    author VARCHAR(100) NOT NULL,
    isbn VARCHAR(13) NOT NULL,
    available_copies INT NOT NULL DEFAULT 1
);

CREATE TABLE members (
    member_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL,
    joined_date DATE NOT NULL
);

CREATE TABLE loans (
    loan_id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    member_id INT NOT NULL,
    loan_date DATE NOT NULL,
    return_date DATE,

    CONSTRAINT fk_loan_book
        FOREIGN KEY (book_id)
        REFERENCES books(book_id),

    CONSTRAINT fk_loan_member
        FOREIGN KEY (member_id)
        REFERENCES members(member_id)
);
ALTER TABLE books
ADD CONSTRAINT uq_books_isbn
UNIQUE (isbn);

ALTER TABLE members
ADD CONSTRAINT uq_members_email
UNIQUE (email);

ALTER TABLE books
ADD CONSTRAINT chk_available_copies
CHECK (available_copies >= 0);

ALTER TABLE loans
ADD CONSTRAINT chk_return_date
CHECK (
    return_date IS NULL
    OR return_date >= loan_date
);