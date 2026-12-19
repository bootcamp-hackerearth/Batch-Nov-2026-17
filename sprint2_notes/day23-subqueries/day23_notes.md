# Day 23 Notes – Subqueries & Correlated Subqueries
W5D3 | 16-12-2026 | Pod plan MC-23 | Branch: `day23-subqueries / feature/subquery-queries`

## What it is
A subquery is a query inside another query. A scalar subquery returns one value, EXISTS tests whether rows exist, and a correlated subquery refers to the outer query and runs per outer row. A CTE (`WITH`) names a subquery to make the SQL readable.

## Why it is used
Questions such as 'assets with more alerts than average' or 'latest reading per sensor' are naturally written with subqueries, and they appear in the health and metrics endpoints.

## Key terms
- Scalar subquery
- EXISTS
- Correlated subquery
- CTE (`WITH`)
- Derived table

## Explain it in 5 points
1. A subquery feeds a value or a set into the outer query.
2. EXISTS is efficient for yes/no checks.
3. A correlated subquery depends on the outer row.
4. CTEs improve readability.
5. Sometimes a JOIN is a faster alternative.

## Where it is used in MFG-CP-05
Latest reading per sensor using a correlated subquery on `reading.recorded_at`.

## Today's project task (MFG-CP-05)
Implement `GET /api/v1/models/{version}/metrics` (404 if not found). Automate acceptance tests T-01 (Threshold) and T-02 (Persistence) in pytest or Postman.

## Doubts to clear with pod or trainer
- How do tests set up their own data?
- What does T-02 persistence need to prove exactly?

## My own notes
(Write in your own words after the discussion.)
