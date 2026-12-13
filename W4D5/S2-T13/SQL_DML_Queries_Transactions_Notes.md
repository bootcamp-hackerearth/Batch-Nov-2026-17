# S2-T13 – SQL DML, Queries & Transactions

## 1. What I Learned Today

Today I learned about SQL DML, SELECT queries, and Transactions in MySQL. These concepts help us insert, retrieve, modify, and manage data safely in a database.

## 2. DML – Data Manipulation Language

**Definition:** DML is used to insert, update, and delete records in database tables.

### Important DML Commands

| Command | Simple Definition | Purpose |
|---|---|---|
| INSERT | Adds new records | Store new data |
| UPDATE | Modifies existing records | Change existing data |
| DELETE | Removes records | Delete unwanted data |

### Examples

**INSERT**
```sql
INSERT INTO items (item_id, item_name)
VALUES (1, 'Steel');
```
Used to add a new item.

**UPDATE**
```sql
UPDATE items
SET item_name = 'Steel Rod'
WHERE item_id = 1;
```
Used to modify an existing item.

**DELETE**
```sql
DELETE FROM items
WHERE item_id = 1;
```
Used to remove a particular item.

**Important:** Always use a proper WHERE condition with UPDATE and DELETE to avoid modifying or deleting unintended records.

## 3. SELECT Queries

**Definition:** SELECT is used to retrieve data from one or more database tables.

### Important SELECT Clauses

| Clause | Purpose |
|---|---|
| SELECT | Chooses the columns |
| FROM | Specifies the table |
| WHERE | Filters records |
| ORDER BY | Sorts the result |
| GROUP BY | Groups similar values |
| HAVING | Filters grouped results |
| LIMIT | Restricts the number of rows |

### Examples

**1. Retrieve all records**
```sql
SELECT * FROM items;
```

**2. Retrieve selected columns**
```sql
SELECT item_id, item_name
FROM items;
```

**3. Filter records**
```sql
SELECT *
FROM items
WHERE item_id = 1;
```

**4. Sort records**
```sql
SELECT *
FROM items
ORDER BY item_id DESC;
```

**5. Group records**
```sql
SELECT category, COUNT(*)
FROM items
GROUP BY category;
```

**6. Filter grouped records**
```sql
SELECT category, COUNT(*)
FROM items
GROUP BY category
HAVING COUNT(*) > 2;
```

## 4. Aggregate Functions

**Definition:** Aggregate functions perform calculations on multiple records and return a single result.

| Function | Purpose |
|---|---|
| COUNT() | Counts records |
| SUM() | Calculates total |
| AVG() | Calculates average |
| MIN() | Finds minimum value |
| MAX() | Finds maximum value |

Example:
```sql
SELECT COUNT(*) FROM items;
SELECT AVG(price) FROM items;
SELECT MAX(price) FROM items;
```

## 5. SQL Transactions

**Definition:** A transaction is a group of SQL operations treated as one unit of work.

Transactions help maintain data consistency and prevent incomplete database changes.

### Important Transaction Commands

| Command | Simple Definition |
|---|---|
| START TRANSACTION | Begins a transaction |
| COMMIT | Permanently saves changes |
| ROLLBACK | Cancels uncommitted changes |
| SAVEPOINT | Creates a point to return to |
| ROLLBACK TO SAVEPOINT | Returns to a saved point |

### Transaction Example

```sql
START TRANSACTION;

UPDATE items
SET quantity = 50
WHERE item_id = 1;

COMMIT;
```

The changes are permanently saved using COMMIT.

### ROLLBACK Example

```sql
START TRANSACTION;

UPDATE items
SET quantity = 100
WHERE item_id = 1;

ROLLBACK;
```

The uncommitted update is cancelled.

### SAVEPOINT Example

```sql
START TRANSACTION;

UPDATE items
SET quantity = 50
WHERE item_id = 1;

SAVEPOINT first_update;

UPDATE items
SET quantity = 100
WHERE item_id = 2;

ROLLBACK TO SAVEPOINT first_update;

COMMIT;
```

The second update is undone, while the first update is retained and committed.

## 6. Application in MFG-CP-01

MFG-CP-01 is a Material Requirements Planning project.

These SQL concepts can be applied in the following ways:

1. INSERT – Add new material or item records.
2. SELECT – Retrieve item details and material requirements.
3. UPDATE – Modify item details, lead time, or lot-size information.
4. DELETE – Remove records when deletion is permitted by the application rules.
5. Transactions – Manage related inventory or material updates safely.

These are examples of how SQL can support the project; the exact implementation depends on the project database design.

## 7. Key Takeaways

- DML is used to insert, update, and delete records.
- SELECT is used to retrieve information from tables.
- WHERE filters records based on conditions.
- GROUP BY groups records, and HAVING filters grouped results.
- Transactions help save or undo database changes safely.

## 8. My Practice

Today I studied SQL DML commands, SELECT queries, aggregate functions, and transaction commands.

I understood how to insert, retrieve, update, and delete records. I also learned how COMMIT, ROLLBACK, and SAVEPOINT help manage database changes.

**My key learning:** SQL helps us manage database records, retrieve useful information, and maintain data consistency using transactions.
