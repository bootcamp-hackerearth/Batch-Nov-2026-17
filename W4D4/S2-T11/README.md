# S2-T11 – SQL DDL Hands-on Practice

## Objective
To practise SQL DDL commands and create a library database with relational tables and constraints.

## Database
- Database name: `library_db`
- Tables: `books`, `members`, `loans`

## Tables and Relationships
- `books`: Stores book details.
- `members`: Stores member details.
- `loans`: Stores borrowing details.
- `loans.book_id` references `books.book_id`.
- `loans.member_id` references `members.member_id`.

## Constraints Practised
1. PRIMARY KEY – Uniquely identifies each record.
2. FOREIGN KEY – Connects related tables.
3. UNIQUE – Prevents duplicate ISBN and email values.
4. NOT NULL – Prevents missing required values.
5. CHECK – Validates publication year, age and loan dates.

## Validation
Tested duplicate ISBN, duplicate email, invalid publication year, invalid member age and an invalid book ID. MySQL rejected the invalid records as expected.

## Result
Successfully created the library database and its three relational tables, inserted valid sample records and tested the constraints.