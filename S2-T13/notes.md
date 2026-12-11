# S2-T13 – SQL DML, Queries & Transactions

## Core Concepts

1. Data Manipulation Language is used to insert, update and delete records stored in database tables.

2. SELECT queries retrieve data using clauses such as WHERE, ORDER BY, LIMIT, LIKE and BETWEEN.

3. Transactions group related database operations into a single logical unit.

4. COMMIT permanently saves transaction changes, while ROLLBACK undoes uncommitted changes.

5. ACID properties help maintain reliable and consistent database transactions.

## Key SQL Commands

- INSERT INTO
- SELECT
- UPDATE
- DELETE
- START TRANSACTION
- COMMIT
- ROLLBACK

## Application in MFG-CP-05

DML operations are used to store sensor readings, retrieve asset information, update alert statuses and record maintenance activities.

### Practical Example

When an alert is confirmed, the alert status must be updated and a corresponding work order created. A transaction can ensure that both operations succeed together or are rolled back if an operation fails.
