# S2-T11 – SQL DDL Guided Hands-on Practice

## Goal
Create `library_db` with `books`, `members`, and `loans`; use keys and constraints; test invalid inserts; save the schema as `schema.sql`.

## Files
- `sql/schema.sql` – database and table creation statements.
- `sql/valid_and_invalid_tests.sql` – sample inserts, verification queries, and invalid test statements.

## Quick instructions (MySQL Workbench)
1. Open MySQL Workbench and connect to your local MySQL server.
2. Open `sql/schema.sql` in a query tab.
3. Execute the whole script (lightning icon).
4. Refresh the SCHEMAS panel. Expand `library_db` > Tables. You should see `books`, `members`, and `loans`.
5. Take a screenshot of the successful execution and the three tables.
6. Open `sql/valid_and_invalid_tests.sql` in a query tab.
7. Execute the valid INSERT statements first, then run the SELECT statements. Take a screenshot of the inserted records.
8. For each invalid test, remove the `--` comment markers from only that one INSERT statement and execute it separately. It should be rejected by the relevant constraint. Restore the comment markers afterward. Capture the error.
9. Keep `sql/schema.sql` in your repository as the required schema file.

## Constraints demonstrated
- PRIMARY KEY: identifies each book, member, and loan.
- FOREIGN KEY: connects each loan to an existing book and member.
- UNIQUE: prevents duplicate ISBN and email values.
- NOT NULL: requires important fields.
- CHECK: restricts publication year, member age, and loan dates.

## Important
- This is a separate practice database and does not modify `condition_monitoring`.
- MySQL 8.0.16+ is recommended because earlier MySQL 8.0 versions may not enforce CHECK constraints.
- If `library_db` already exists from earlier practice, inspect it before running the script. `IF NOT EXISTS` does not replace existing tables.
- Do not drop existing tables blindly. Share any error before changing the schema.
- Sample dates are practice data only.

## Evidence checklist
- Screenshot 1: successful schema execution.
- Screenshot 2: three tables visible under `library_db`.
- Screenshot 3: valid sample records.
- Further screenshots: invalid inserts rejected by UNIQUE, CHECK, and FOREIGN KEY.
