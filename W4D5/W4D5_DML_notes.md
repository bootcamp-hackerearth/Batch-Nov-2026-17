# Day 20 – SQL DML, Queries & Transactions

## 1. DML (Data Manipulation Language)
DML is used to work with records stored in database tables. DDL defines table structure, while DML manages data. SELECT retrieves data and is also commonly classified as DQL.

## 2. INSERT
Adds new records to a table. Multiple rows can be inserted in one statement to reduce database communication. Inserted values must satisfy table constraints.

```sql
INSERT INTO trainees (name, email, score, batch_id)
VALUES ('Alice', 'alice@example.com', 90, 1);

INSERT INTO trainees (name, email, score, batch_id) VALUES
('Bob', 'bob@example.com', 75, 1),
('Charlie', 'charlie@example.com', 85, 1);

-- Copy matching records into an existing compatible table
INSERT INTO trainees_archive
SELECT * FROM trainees WHERE score < 60;
```

## 3. SELECT and DISTINCT
- `SELECT`: Retrieves data.
- `SELECT *`: Retrieves all columns.
- `DISTINCT`: Removes duplicate combinations of selected values.
- `AS`: Gives a temporary alias to a column or table.
- Computed columns: Calculate values within a query.

```sql
SELECT name, score FROM trainees;
SELECT DISTINCT batch_id FROM trainees;
SELECT name AS trainee_name, score >= 60 AS is_passing FROM trainees;
```

## 4. WHERE
Filters records based on conditions.

| Operator | Purpose |
|---|---|
| =, !=, >, <, >=, <= | Compare values |
| BETWEEN | Check an inclusive range |
| IN / NOT IN | Check list membership or exclusion |
| LIKE | Match text patterns |
| IS NULL / IS NOT NULL | Check missing or non-missing values |
| AND / OR | Combine conditions |

```sql
SELECT * FROM trainees WHERE score >= 60;
SELECT * FROM trainees WHERE score BETWEEN 70 AND 90;
SELECT * FROM trainees WHERE batch_id IN (1, 2);
SELECT * FROM trainees WHERE name LIKE 'A%';
SELECT * FROM trainees WHERE email IS NULL;
SELECT * FROM trainees WHERE batch_id = 1 AND (score >= 90 OR name LIKE 'A%');
```

`%` matches zero or more characters; `_` matches exactly one character. Use `IS NULL`, not `= NULL`.

## 5. ORDER BY, LIMIT and OFFSET
- `ORDER BY`: Sorts results using ASC (ascending) or DESC (descending).
- `LIMIT`: Restricts the number of returned rows.
- `OFFSET`: Skips a specified number of rows.
- Pagination: Divides results into pages.

```sql
SELECT * FROM trainees ORDER BY score DESC;
SELECT * FROM trainees ORDER BY id LIMIT 10 OFFSET 20;
```

The second query retrieves page 3 with 10 records per page.

`OFFSET = (page - 1) * per_page`

Use a consistent ORDER BY with a unique tiebreaker for reliable pagination.

## 6. UPDATE
Modifies existing records. SET can change one or multiple columns.

```sql
SELECT * FROM trainees WHERE id = 1;
UPDATE trainees SET score = 95 WHERE id = 1;
SELECT * FROM trainees WHERE id = 1;
```

Without WHERE, UPDATE can modify every record.

## 7. DELETE
Removes records from a table.

```sql
SELECT * FROM trainees WHERE id = 1;
DELETE FROM trainees WHERE id = 1;
SELECT * FROM trainees WHERE id = 1;
```

| DELETE | TRUNCATE |
|---|---|
| Removes selected or all rows | Removes all rows |
| Supports WHERE | Does not support WHERE |
| Can be rolled back before commit in InnoDB | Cannot be rolled back in MySQL |
| Normally retains AUTO_INCREMENT | Resets AUTO_INCREMENT |

Foreign key behaviour:
- RESTRICT: Prevents deletion of a parent record with related child records.
- CASCADE: Automatically deletes related child records.

## 8. Transactions (Supplementary)
A transaction groups database operations into one unit of work.

- `START TRANSACTION`: Begins a transaction.
- `COMMIT`: Saves changes permanently.
- `ROLLBACK`: Reverses uncommitted changes in transactional tables.
- `SAVEPOINT`: Creates a point for partial rollback.

```sql
START TRANSACTION;
SELECT * FROM trainees WHERE id = 1;
UPDATE trainees SET score = 85 WHERE id = 1;
SELECT * FROM trainees WHERE id = 1;
ROLLBACK;
```

The update is reversed for a transactional table such as InnoDB. Transactions are briefly referenced in the Day 20 study pack and covered in detail on Day 22.

## 9. Application in MFG-CP-05

| Concept | Possible project application |
|---|---|
| INSERT | Register assets, sensors and readings |
| SELECT | Retrieve assets and alerts |
| DISTINCT | Retrieve unique asset categories |
| WHERE | Filter abnormal sensor readings |
| ORDER BY | Sort alerts by severity or timestamp |
| LIMIT and OFFSET | Paginate API responses |
| UPDATE | Modify asset details and alert status |
| DELETE | Remove unwanted records safely |
| Transactions | Maintain consistency across related operations |

## 10. Important points
- Specify column names in INSERT and application SELECT queries.
- Use IS NULL instead of = NULL.
- Use parentheses when combining conditions.
- Use ORDER BY for pagination.
- Run SELECT with the same WHERE condition before every UPDATE or DELETE.
- Verify records after modification or deletion.
- Check foreign key relationships before deleting records.
- Use transactions for safe related changes.

Source: Day 20 Trainee Study Pack, MySQL 8.4, study notes sections 1–6. Transaction basics and project applications are supplementary.
