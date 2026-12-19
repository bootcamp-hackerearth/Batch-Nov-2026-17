# Day 19 (W4D4) – SQL DDL: Databases, Tables & Constraints
Task: S2-T11 | Date: 10-12-2026 | Branch: `day19-sql-ddl` / `feature/schema`

## Plan
1. (25 min) Install MySQL and connect
2. (35 min) Create `library_db` with `books`, `members`, `loans` with keys
3. (30 min) Add UNIQUE and CHECK constraints, test invalid inserts
4. (30 min) Save as `schema.sql`

```sql
CREATE DATABASE library_db;
USE library_db;

CREATE TABLE books (
  book_id INT AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(200) NOT NULL,
  author VARCHAR(100) NOT NULL,
  isbn VARCHAR(20) NOT NULL UNIQUE,
  copies INT NOT NULL DEFAULT 1,
  CONSTRAINT chk_copies CHECK (copies >= 0)
);

CREATE TABLE members (
  member_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(120) NOT NULL UNIQUE,
  joined_on DATE NOT NULL
);

CREATE TABLE loans (
  loan_id INT AUTO_INCREMENT PRIMARY KEY,
  book_id INT NOT NULL,
  member_id INT NOT NULL,
  loan_date DATE NOT NULL,
  due_date DATE NOT NULL,
  return_date DATE NULL,
  FOREIGN KEY (book_id) REFERENCES books(book_id),
  FOREIGN KEY (member_id) REFERENCES members(member_id),
  CONSTRAINT chk_dates CHECK (due_date >= loan_date)
);
```

## Test invalid inserts (each must fail)
- Duplicate ISBN or email (UNIQUE)
- `copies = -1` (CHECK)
- Loan with a non-existent `book_id` (FOREIGN KEY)
- `due_date` earlier than `loan_date` (CHECK)

## Key points
- PRIMARY KEY identifies a row; FOREIGN KEY links tables; UNIQUE prevents duplicates; CHECK enforces rules (enforced in MySQL 8.0.16+).
- Create parent tables before child tables.

## Verify
`SHOW TABLES;`, `DESCRIBE loans;`, screenshots of the failed inserts, `schema.sql` committed.
