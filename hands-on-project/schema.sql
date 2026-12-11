-- library_db schema. WARNING: re-running this drops the three tables and their data.
CREATE DATABASE IF NOT EXISTS library_db;
USE library_db;
DROP TABLE IF EXISTS loans;
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS members;

CREATE TABLE books (
  id               INT AUTO_INCREMENT PRIMARY KEY,
  title            VARCHAR(200) NOT NULL,
  author           VARCHAR(100) NOT NULL,
  isbn             VARCHAR(13)  NOT NULL,
  published_year   INT NOT NULL,
  copies_available INT NOT NULL DEFAULT 1,
  CONSTRAINT uq_books_isbn UNIQUE (isbn),
  CONSTRAINT chk_books_year CHECK (published_year BETWEEN 1450 AND 2100),
  CONSTRAINT chk_books_copies CHECK (copies_available >= 0)
);

CREATE TABLE members (
  id        INT AUTO_INCREMENT PRIMARY KEY,
  name      VARCHAR(100) NOT NULL,
  email     VARCHAR(255) NOT NULL,
  joined_on DATE NOT NULL DEFAULT (CURRENT_DATE),
  CONSTRAINT uq_members_email UNIQUE (email)
);

CREATE TABLE loans (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  book_id     INT NOT NULL,
  member_id   INT NOT NULL,
  loaned_on   DATE NOT NULL,
  due_on      DATE NOT NULL,
  returned_on DATE NULL,
  -- RESTRICT: loan history must not disappear silently
  CONSTRAINT fk_loans_book FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE RESTRICT,
  CONSTRAINT fk_loans_member FOREIGN KEY (member_id) REFERENCES members(id) ON DELETE RESTRICT,
  CONSTRAINT chk_loans_due CHECK (due_on >= loaned_on),
  CONSTRAINT chk_loans_returned CHECK (returned_on >= loaned_on)
);

CREATE INDEX idx_loans_book_id ON loans(book_id);
CREATE INDEX idx_loans_member_id ON loans(member_id);
