# Day 21 Notes – SQL Aggregates & Grouping
W5D1 | 14-12-2026 | Pod plan MC-21 | Branch: `day21-sql-aggregates / feature/aggregate-queries`

## What it is
Aggregate functions (COUNT, SUM, AVG, MIN, MAX) summarise many rows into one value. GROUP BY makes one summary per group; HAVING filters those groups; CASE classifies values into categories.

## Why it is used
Condition monitoring is summary-driven: average vibration per window, count of alerts per asset, number of false alarms. These are aggregate queries.

## Key terms
- COUNT, SUM, AVG, MIN, MAX
- GROUP BY, HAVING
- CASE WHEN
- WHERE vs HAVING

## Explain it in 5 points
1. Aggregates collapse rows into a summary.
2. GROUP BY gives one result row per group.
3. WHERE filters rows; HAVING filters groups.
4. CASE turns values into labels.
5. NULLs are ignored by most aggregates.

## Where it is used in MFG-CP-05
Count of alerts per asset grouped by status to feed the health summary.

## Today's project task (MFG-CP-05)
Implement `POST /api/v1/alerts/{alert_id}/confirm` (confirm and create work order) and `POST /api/v1/alerts/{alert_id}/false-alarm`; both return 409 if the alert is not new.

## Doubts to clear with pod or trainer
- Why must all non-aggregated columns be in GROUP BY?
- How does COUNT(*) differ from COUNT(column)?

## My own notes
(Write in your own words after the discussion.)
