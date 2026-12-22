# S2-T23 – SQL Subqueries & Correlated Subqueries

## Tasks
1. Find books borrowed more than the average using a scalar subquery.
2. Find members with an active loan using EXISTS.
3. Find each member's latest loan using a correlated subquery.
4. Rewrite two reports using WITH (CTEs) and save all queries in `sql/subqueries.sql`.

## Database safety
All scripts use a separate database named `s2_t23_subqueries_practice`.
They do not modify the main `condition_monitoring` database.

## Run in MySQL Workbench
1. Open `sql/01_setup_and_seed.sql`, select all and execute.
2. Open `sql/subqueries.sql`.
3. Run each query separately and inspect the Result Grid.
4. Save screenshots in `screenshots/`.

The setup script drops and recreates tables only inside `s2_t23_subqueries_practice`. Do not rerun it if you need to preserve data already in this practice database.

## Expected sample data
- 3 authors
- 5 books
- 4 members
- 8 loans
- Loan counts are distributed so some books are above the average borrowed count.
- One member has no active loan.

## Screenshots
1. `01_database_and_seed_data.png`
2. `02_scalar_subquery_above_average.png`
3. `03_exists_active_loans.png`
4. `04_correlated_latest_loan.png`
5. `05_cte_report_one.png`
6. `06_cte_report_two.png`

## Submission
Submit `README.md`, `sql/01_setup_and_seed.sql`, `sql/subqueries.sql`, and screenshots.
Do not upload `venv/`, `__pycache__/`, or database files.
