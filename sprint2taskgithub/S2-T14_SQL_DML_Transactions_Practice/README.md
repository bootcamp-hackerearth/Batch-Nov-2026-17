# S2-T14 – SQL DML, Queries & Transactions

## Task requirements
1. Insert seed data into all tables.
2. Write 10 SELECT queries and save them in `sql/03_queries.sql`.
3. Start a loan transaction, trigger a deliberate error, and roll it back.
4. Verify the data is unchanged after rollback.

## Safety
All scripts use the separate database `s2_t14_library_practice`. They do not use
or modify `condition_monitoring`, `condition_monitoring_s2_t09`, or `library_db`.
Before running scripts, check `SELECT DATABASE();`.

## Quick steps
1. Extract this ZIP.
2. Open `sql/01_schema.sql` in MySQL Workbench and execute the whole file.
3. Open `sql/02_seed_data.sql` and execute the whole file.
4. Open `sql/03_queries.sql` and execute the 10 SELECT queries.
5. Open `sql/04_transaction_rollback.sql`:
   - Run Part A and note the loan count.
   - Run `START TRANSACTION` and the valid INSERT in Part B.
   - Run the marked invalid INSERT in Part C separately. Expected: foreign-key error.
   - Run `ROLLBACK;` in Part D explicitly.
   - Run Part E and compare the count. It should match Part A.

Important: MySQL does not automatically roll back the whole transaction after one
statement fails. Execute `ROLLBACK;` yourself.

## Screenshots
Save screenshots in `screenshots/`:
1. `01_database_tables.png` – selected database and SHOW TABLES.
2. `02_seed_data.png` – inserted rows and table outputs.
3. `03_select_queries.png` – outputs of the 10 SELECT queries.
4. `04_forced_error.png` – foreign-key error.
5. `05_rollback_verification.png` – before/after loan counts match.

## Git submission
Copy this `S2-T14` folder into your assigned MFG-CP-01 repository:
```bash
git status
git add S2-T14/
git commit -m "S2-T14: Add SQL seed data, queries, and rollback practice"
git push origin day20-sql-dml-transactions
```
Use your trainer's exact branch name if different. Do not upload database backups.
