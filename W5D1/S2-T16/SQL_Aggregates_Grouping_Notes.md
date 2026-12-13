# S2-T16 – SQL Aggregates & Grouping

## 1. What are Aggregate Functions?

Aggregate functions perform calculations on multiple rows and return a single result.

They are used to summarize data in a database.

## 2. Types of Aggregate Functions

### COUNT()
Counts the number of rows.

```sql
SELECT COUNT(*) FROM asset;
```

**Use:** To find the total number of machines.

### SUM()
Calculates the total of a numeric column.

```sql
SELECT SUM(quantity) FROM material;
```

**Use:** To calculate the total material quantity.

### AVG()
Calculates the average value.

```sql
SELECT AVG(value) FROM reading;
```

**Use:** To calculate the average sensor reading.

### MIN()
Returns the smallest value.

```sql
SELECT MIN(value) FROM reading;
```

**Use:** To find the minimum sensor reading.

### MAX()
Returns the largest value.

```sql
SELECT MAX(value) FROM reading;
```

**Use:** To find the maximum sensor reading.

## 3. What is GROUP BY?

`GROUP BY` is used to group rows that have the same value in a column.

Example:

```sql
SELECT status, COUNT(*)
FROM alert
GROUP BY status;
```

**Meaning:** Groups alerts by status and counts how many alerts belong to each status.

## 4. What is HAVING?

`HAVING` is used to filter grouped results.

Example:

```sql
SELECT asset_id, COUNT(*)
FROM alert
GROUP BY asset_id
HAVING COUNT(*) > 2;
```

**Meaning:** Displays only assets that have more than two alerts.

## 5. Difference Between WHERE and HAVING

| WHERE | HAVING |
|---|---|
| Filters individual rows | Filters grouped results |
| Used before GROUP BY | Used after GROUP BY |
| Cannot normally filter aggregate results | Can filter aggregate results |

## 6. SQL Execution Order

Remember this logical order:

1. FROM
2. WHERE
3. GROUP BY
4. HAVING
5. SELECT
6. ORDER BY
7. LIMIT

## 7. Application in MFG-CP-05

In the Predictive Maintenance project:

- COUNT() – Count total alerts.
- AVG() – Calculate average sensor readings.
- MAX() – Find the maximum vibration reading.
- MIN() – Find the minimum temperature.
- GROUP BY – Group alerts by asset or status.
- HAVING – Find assets with more than a specified number of alerts.
