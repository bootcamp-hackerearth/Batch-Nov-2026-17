# S2-T30 Demo Checklist

- [ ] Show `.env` exists locally (do not reveal its contents).
- [ ] Show `.env.example` with placeholders.
- [ ] Show `.gitignore` excludes `.env`.
- [ ] Show Flask-Migrate initialization and migration history.
- [ ] Show generated migration scripts and explain that every model module is imported.
- [ ] Run `flask db upgrade` and `flask db current`.
- [ ] Show MySQL `SHOW TABLES` output, including `alembic_version`.
- [ ] Import the Postman collection and execute all eight requests.
- [ ] Show API README setup, migration, and endpoint documentation.
- [ ] Run the project test suite.
- [ ] Show `git status` and confirm `.env` is not staged or tracked.
