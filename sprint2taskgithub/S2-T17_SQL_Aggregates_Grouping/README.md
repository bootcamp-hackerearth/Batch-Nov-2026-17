# S2-T17 – SQL Aggregates & Grouping

## Safety
This exercise uses a separate MySQL database: `s2_t17_aggregates_practice`. It does not modify your MFG-CP-05 `condition_monitoring` database.

## Steps
1. Open a NEW SQL tab in MySQL Workbench.
2. Run `sql/01_setup_and_seed.sql` from top to bottom.
3. Confirm `SELECT DATABASE()` shows `s2_t17_aggregates_practice`.
4. Open `sql/aggregates.sql` and execute each numbered query separately.
5. Capture screenshots of the Result Grid and save them in `screenshots/`.

The setup script drops/recreates only tables in `s2_t17_aggregates_practice`. Do not rerun it if you need to preserve practice data.

## Ten queries
1. Count books.
2. Count members.
3. Total, returned and not-returned loan counts.
4. Average, minimum and maximum loan duration.
5. Books grouped by author.
6. Authors with more than one book (HAVING).
7. Loans grouped by member.
8. Members with at least two loans (HAVING).
9. CASE classification: Returned, On Time, Overdue.
10. Count loans by CASE classification.

## Screenshots
- Setup: selected database and tables.
- Queries 1–4: counts and loan statistics.
- Queries 5–8: GROUP BY and HAVING.
- Queries 9–10: CASE classification and grouped counts.
