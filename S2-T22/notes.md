# S2-T22 – Subqueries and Correlated Subqueries

## Core Concepts

- A subquery is a SQL query nested inside another query.
- A scalar subquery returns a single value for comparison.
- A correlated subquery references values from the outer query.
- EXISTS checks whether matching records are available.
- Common Table Expressions (CTEs) use WITH to simplify complex queries.

## Application in MFG-CP-05

Subqueries can identify assets with above-average sensor readings, assets with existing alerts and the latest readings recorded for each asset.

## Practical Example

Retrieve sensor readings that exceed the average reading of their respective sensor using a correlated subquery.
