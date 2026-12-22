# S2-T29 Demo Checklist and Viva

## Demo sequence
1. Explain the purpose of Flask-Migrate.
2. Show the first migration created for the `assets` table.
3. Run and explain `flask --app run.py db upgrade`.
4. Add `status` to the model, generate a second migration, review it, and upgrade.
5. Verify the column in MySQL Workbench using `DESCRIBE assets;`.
6. Import the Postman collection and demonstrate health, list, create, and get endpoints.
7. Show `.env.example` and `.gitignore`; confirm `.env` is not staged.

## Five viva questions
**1. What is Flask-Migrate?**  
A Flask extension that uses Alembic to manage database schema migrations for SQLAlchemy models.

**2. Difference between migrate and upgrade?**  
`migrate` generates a migration script; `upgrade` applies it to the database.

**3. Why do we need migration history?**  
It records schema changes and helps teams apply changes in a consistent order.

**4. Why should `.env` not be committed?**  
It can contain passwords, secret keys, and environment-specific configuration.

**5. What should we check before applying a migration?**  
Review the generated operations, confirm the target database, and ensure the change is safe for existing data.
