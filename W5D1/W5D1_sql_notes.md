# Day 21 – SQL: JOINs and Aggregation

## 1. INNER JOIN
- Combines rows with matching values in both tables.
- Unmatched rows are excluded.
- `ON` specifies the joining condition.
- Table aliases make queries shorter and clearer.

```sql
SELECT t.name, b.name AS batch_name
FROM trainees AS t
INNER JOIN batches AS b ON t.batch_id = b.id;
```

## 2. LEFT JOIN and RIGHT JOIN
- `LEFT JOIN` keeps all rows from the left table.
- `RIGHT JOIN` keeps all rows from the right table.
- Unmatched columns are returned as `NULL`.
- `LEFT JOIN` with `IS NULL` helps find records without matches.
- RIGHT JOIN can be rewritten as LEFT JOIN by swapping the tables.

```sql
SELECT t.name
FROM trainees AS t
LEFT JOIN submissions AS s ON s.trainee_id = t.id
WHERE s.id IS NULL;
```

## 3. Self-Join
- Joins a table with itself using two different aliases.
- Useful for mentor–mentee or employee–manager relationships.
- A self-referencing foreign key points to the same table's primary key.
- `ON DELETE SET NULL` clears the reference when the referenced record is deleted.

```sql
SELECT mentee.name AS trainee, mentor.name AS mentor
FROM trainees AS mentee
LEFT JOIN trainees AS mentor ON mentee.mentor_id = mentor.id;
```

## 4. Aggregate Functions

| Function | Purpose |
|---|---|
| `COUNT(*)` | Counts all rows |
| `COUNT(column)` | Counts non-NULL values |
| `SUM()` | Calculates the total |
| `AVG()` | Calculates the average |
| `MIN()` | Returns the minimum value |
| `MAX()` | Returns the maximum value |

```sql
SELECT COUNT(*), AVG(score), MIN(score), MAX(score)
FROM trainees;
```

## 5. GROUP BY
- Groups rows with similar values.
- Calculates aggregate results separately for each group.
- Can group by one or multiple columns.
- As a general rule, include non-aggregated selected columns in GROUP BY.

```sql
SELECT batch_id, COUNT(*) AS trainee_count, AVG(score) AS avg_score
FROM trainees
GROUP BY batch_id;
```

## 6. HAVING
- Filters groups after aggregation.
- `WHERE` filters individual rows before grouping.
- Use HAVING to filter based on aggregate results.

```sql
SELECT batch_id, COUNT(*) AS trainee_count
FROM trainees
GROUP BY batch_id
HAVING COUNT(*) > 2;
```

## 7. Query Processing Order

`FROM / JOIN → WHERE → GROUP BY → Aggregation → HAVING → SELECT → ORDER BY`

## 8. Additional Concepts
- Table and column aliases using `AS`.
- Joining three or more tables.
- Handling NULL values in joins and aggregate functions.
- Avoiding ambiguous column references.
- Avoiding aggregate conditions directly in WHERE.

