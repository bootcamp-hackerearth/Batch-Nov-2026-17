# Day 22 Notes – SQL JOINs
W5D2 | 15-12-2026 | Pod plan MC-22 | Branch: `day22-sql-joins / feature/join-queries`

## What it is
A JOIN combines rows from two or more tables using related columns. INNER JOIN returns only matches, LEFT JOIN keeps all rows from the left table, and a self join joins a table to itself.

## Why it is used
MFG-CP-05 data is split over tables: asset, sensor, reading, alert, failure_event, model_version. Reports (for example alerts with asset and sensor details) need joins.

## Key terms
- INNER JOIN, LEFT JOIN
- `ON` condition
- Self join
- `IS NULL` to find missing matches
- Table aliases

## Explain it in 5 points
1. Join on keys, not on guesses.
2. INNER JOIN drops non-matching rows; LEFT JOIN keeps them.
3. LEFT JOIN with IS NULL finds rows without a match.
4. A self join compares rows in the same table.
5. Use aliases to keep queries readable.

## Where it is used in MFG-CP-05
Alert list joined with `asset` and `sensor` to show names instead of ids.

## Today's project task (MFG-CP-05)
Implement `POST /api/v1/failures` (record a failure label; 422 for future time) and `POST /api/v1/models/train` (train and evaluate; 409 if already running).

## Doubts to clear with pod or trainer
- How are failures linked to earlier readings for labelling?
- How do we detect that a training run is already in progress?

## My own notes
(Write in your own words after the discussion.)
