# Day 22 – SQL: Transactions (TCL) and Subqueries

## 1. Transactions
- **Transaction:** Groups related SQL operations into one all-or-nothing unit.
- **Atomicity:** Ensures that all operations in a transaction succeed together or none take effect.
- **Autocommit:** MySQL automatically commits individual statements by default.

## 2. Transaction Control Language (TCL)
- `START TRANSACTION`: Begins a transaction.
- `COMMIT`: Permanently saves changes.
- `ROLLBACK`: Undoes uncommitted changes.
- Use `SELECT` to verify changes before committing.

```sql
START TRANSACTION;
UPDATE trainees SET score = 80 WHERE id = 1;
SELECT * FROM trainees WHERE id = 1;
COMMIT;
```

## 3. SAVEPOINT
- `SAVEPOINT`: Creates a checkpoint inside a transaction.
- `ROLLBACK TO SAVEPOINT`: Undoes changes after the checkpoint while preserving earlier work.
- A savepoint does not permanently save changes; a final `COMMIT` is required.

```sql
START TRANSACTION;
UPDATE trainees SET score = 80 WHERE id = 1;
SAVEPOINT sp1;
UPDATE trainees SET score = 90 WHERE id = 2;
ROLLBACK TO SAVEPOINT sp1;
COMMIT;
```

## 4. Scalar and Table Subqueries
A subquery is a `SELECT` statement nested inside another SQL statement.

- **Scalar subquery:** Produces a single value, such as an average.

```sql
SELECT name, score FROM trainees
WHERE score > (SELECT AVG(score) FROM trainees);
```

- **Table subquery:** Returns rows that can be used with `IN` to filter results.

```sql
SELECT name FROM trainees
WHERE batch_id IN (
    SELECT id FROM batches WHERE started_on > '2026-01-01'
);
```

## 5. Subqueries in SELECT and FROM
- **SELECT subquery:** Adds a computed value alongside each result row.

```sql
SELECT name, score,
    (SELECT AVG(score) FROM trainees) AS overall_avg
FROM trainees;
```

- **FROM subquery (derived table):** Treats the inner query's result as a table. MySQL requires an alias for every derived table.

```sql
SELECT batch_id, avg_score
FROM (
    SELECT batch_id, AVG(score) AS avg_score
    FROM trainees GROUP BY batch_id
) AS ba
WHERE avg_score >= 70;
```

## 6. Correlated Subqueries
- A correlated subquery depends on a value from the outer query.
- It conceptually evaluates the inner query for each outer row.
- Example: Find trainees scoring above their own batch average.

```sql
SELECT name, score FROM trainees AS t
WHERE score > (
    SELECT AVG(score) FROM trainees AS i
    WHERE i.batch_id = t.batch_id
);
```

## 7. Subqueries vs JOINs
- Subqueries and JOINs can sometimes produce equivalent results.
- A derived-table JOIN can calculate group averages and join them back to individual rows.
- Correlated subqueries may be easier to read, while derived-table JOINs may perform better on large datasets. Actual performance should be measured.

**Source:** Day 22 Trainee Study Pack – SQL: Transactions (TCL) and Subqueries, MySQL 8.4.
