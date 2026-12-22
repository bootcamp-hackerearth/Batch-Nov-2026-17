# S2-T20 – SQL JOINS Guided Hands-on

## Tasks
1. List every loan with member and book details using INNER JOIN.
2. Find members without loans using LEFT JOIN ... IS NULL.
3. Find books by the same author using a SELF JOIN.
4. Build a four-table report and save the queries in `sql/joins.sql`.

## Database safety
The scripts use a separate database named `s2_t20_joins_practice`. They do not modify your main `condition_monitoring` database.

## Steps in MySQL Workbench
1. Open `sql/01_setup_and_seed.sql`, select all, and click the lightning icon.
2. Confirm that `SELECT DATABASE()` shows `s2_t20_joins_practice`.
3. Open `sql/joins.sql`.
4. Run each query separately and inspect the Result Grid.
5. Save screenshots in the `screenshots/` folder.

The setup script drops and recreates tables only inside `s2_t20_joins_practice`. Do not rerun it if you need to preserve data already stored in that practice database.

## Expected data
- 3 authors, 5 books, 4 members and 4 loans.
- Meena R has no loan.
- Two authors each have multiple books, so the SELF JOIN returns matching book pairs.

## Screenshots
1. `01_database_and_tables.png`
2. `02_inner_join_loans.png`
3. `03_members_without_loans.png`
4. `04_self_join_books_same_author.png`
5. `05_four_table_report.png`

## Submission
Submit `README.md`, both SQL files and the screenshots. Do not upload database files, `venv/`, or `__pycache__/`.
