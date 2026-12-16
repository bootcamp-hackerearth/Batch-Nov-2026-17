# S2-T22 – SQL Subqueries & Correlated Subqueries

## 1. What is a Subquery?

A subquery is a SQL query written inside another SQL query.

The inner query executes first and its result is used by the outer query.

**Why do we use it?**
- To retrieve data based on another query's result.
- To filter records using calculated values.
- To compare values with averages, maximums or minimums.

**Example:**

```sql
SELECT title, published_year
FROM books
WHERE published_year > (
    SELECT AVG(published_year)
    FROM books
);
```

This query displays books published after the average publication year.

## 2. Types of Subqueries

### A. Scalar Subquery

**Definition:** Returns only one value (one row and one column).

**Example:**

```sql
SELECT title
FROM books
WHERE published_year = (
    SELECT MAX(published_year)
    FROM books
);
```

**Remember:** One value.

### B. Multiple-Row Subquery

**Definition:** Returns multiple rows. Operators like IN, ANY and ALL can be used.

**Example:**

```sql
SELECT title
FROM books
WHERE author_id IN (
    SELECT author_id
    FROM authors
    WHERE country = 'India'
);
```

**Remember:** Multiple values.

### C. Multiple-Column Subquery

**Definition:** Returns more than one column from the inner query.

**Example:**

```sql
SELECT *
FROM books
WHERE (author_id, published_year) IN (
    SELECT author_id, published_year
    FROM books
    WHERE published_year > 1990
);
```


