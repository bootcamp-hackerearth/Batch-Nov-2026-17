# Day 20 Notes – SQL DML, Queries & Transactions
W4D5 | 11-12-2026 | Pod plan MC-20 | Branch: `day20-sql-dml-transactions / feature/seed-queries`

## What it is
DML (Data Manipulation Language) works with rows: `INSERT`, `UPDATE`, `DELETE`, `SELECT`. A transaction groups statements so that they all succeed (`COMMIT`) or all are undone (`ROLLBACK`).

## Why it is used
MFG-CP-05 needs seed data to test the API, SELECT queries for health summaries and alert lists, and transactions when several tables change together (for example confirming an alert and creating a work order).

## Key terms
- `INSERT`, `UPDATE`, `DELETE`, `SELECT`
- `WHERE`, `ORDER BY`, `LIMIT`, `LIKE`
- Transaction, `COMMIT`, `ROLLBACK`
- ACID
- Seed data

## Explain it in 5 points
1. Always use WHERE with UPDATE and DELETE.
2. SELECT with filters and ordering answers most API questions.
3. A transaction is all-or-nothing.
4. Rollback restores the data after an error.
5. Seed data makes manual testing repeatable.

## Where it is used in MFG-CP-05
`GET /api/v1/alerts?status=new&asset_id=` is a filtered SELECT on the `alert` table.

## Today's project task (MFG-CP-05)
Implement `GET /api/v1/assets/{asset_id}/health` (404 if not found) and `GET /api/v1/alerts?status=new&asset_id=`. Milestone: Week 4 checkpoint.

## Doubts to clear with pod or trainer
- Should the endpoint return an empty list or 404 when there are no alerts?
- How is autocommit handled by SQLAlchemy sessions?

## My own notes
(Write in your own words after the discussion.)
