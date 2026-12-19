# Day 25 (W5D5) – Flask-Migrate & Sprint 2 Project Completion
Task: S2-T29 | Date: 18-12-2026 | Branch: `day25-migrations-sprint2` / `feature/sprint2-complete`

## Plan
1. (30 min) `flask db init`, `migrate`, `upgrade`; add a column and upgrade again
2. (25 min) Secrets into `.env`, commit `.env.example`
3. (35 min) API README and updated Postman collection
4. (30 min) Rehearse the demo and five viva answers

## Migrations
```bash
pip install flask-migrate python-dotenv
```
```python
from flask_migrate import Migrate
migrate = Migrate()
# in create_app(): migrate.init_app(app, db)
```
```bash
flask --app run db init
flask --app run db migrate -m "initial tables"
flask --app run db upgrade
# add a column to a model, then:
flask --app run db migrate -m "add column"
flask --app run db upgrade
```
Review the generated file in `migrations/versions/` before upgrading. Commit the `migrations/` folder.

## Environment variables
```
# .env  (never commit; add to .gitignore)
SECRET_KEY=change-me
DATABASE_URL=mysql+pymysql://user:password@localhost/library_db
```
```
# .env.example  (commit this one with fake values)
SECRET_KEY=
DATABASE_URL=
```
```python
import os
from dotenv import load_dotenv
load_dotenv()
SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
```

## API README should contain
Project overview, setup (venv, install, `.env`), DB setup (`flask db upgrade`), how to run, endpoint table (method, path, request, responses and error codes), how to run tests, and the Postman collection file name.

## Demo and viva rehearsal (5 answers to prepare)
1. What is the app factory and why use it?
2. What does a blueprint do?
3. Difference between 400 and 422; what is CORS?
4. Why use an ORM, and what does a migration do?
5. What is a transaction, and when do you roll back?

Demo order: start from an empty DB with `flask db upgrade`, call endpoints in Postman, show a validation error, show the data in MySQL.

## Verify
Migrations run cleanly on an empty database, no secrets in the repo, README and Postman collection pushed.
