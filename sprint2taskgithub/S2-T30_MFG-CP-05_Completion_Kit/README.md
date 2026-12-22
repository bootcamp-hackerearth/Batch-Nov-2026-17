# S2-T30 – Flask-Migrate & Sprint 2 Project Completion
Project: MFG-CP-05 – Predictive Maintenance & Condition Monitoring

This package provides the S2-T30 completion artifacts and an integration patch for the existing Sprint 2 Flask application.

## Scope
1. Flask-Migrate configuration and migration workflow for all registered SQLAlchemy models.
2. Environment-based database URL and secret key configuration.
3. Postman collection covering eight core API operations.
4. API README and verification checklist.

> Integration note: the original integrated project source was not supplied with this request. Therefore this ZIP is an integration kit, not a replacement for the existing project. Preserve your existing models, blueprints, business logic, and endpoint implementations. Apply the snippets below to the matching files in your project. The Postman request bodies are examples and may need field-name adjustments to match your actual validators.

## 1. Install dependencies
```bash
python -m pip install Flask-Migrate python-dotenv
```
Ensure these are also in your existing requirements file:
```text
Flask-Migrate>=4.0
python-dotenv>=1.0
```
Do not replace your existing pinned dependency versions without checking compatibility.

## 2. Environment configuration
Copy `.env.example` to `.env` and fill in your local credentials. Never commit `.env`.

Example:
```env
SECRET_KEY=replace-with-a-long-random-secret
DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/condition_db
```
If the password contains URL-reserved characters (such as `@`, `#`, `/`, or `:`), URL-encode it.

## 3. Flask-Migrate integration
Use `integration_patch/extensions.py` for a shared SQLAlchemy and Migrate instance.

In your existing app factory:
```python
from flask import Flask
from dotenv import load_dotenv
from integration_patch.extensions import db, migrate
from integration_patch.config import Config

def create_app(config_object=Config):
    load_dotenv()
    app = Flask(__name__)
    app.config.from_object(config_object)
    db.init_app(app)
    migrate.init_app(app, db)
    # Keep all your existing CORS and blueprint registrations here.
    return app
```

Important:
- If your project already defines `db = SQLAlchemy()`, keep that instance. Do not create a second SQLAlchemy instance. Initialize `migrate` with your existing `db`.
- Import every model module before Alembic scans metadata. For example, in your existing `run.py`, import your model package/modules after importing the app factory:
```python
from app_factory import create_app
from your_existing_models_package import *  # replace with explicit imports from your project

app = create_app()
```
Prefer explicit imports, not wildcard imports, in your real project.
- Keep the actual project’s current module paths and naming.

## 4. Migration commands
Run from the project root with the virtual environment active:
```bash
python -m flask --app run.py db init
python -m flask --app run.py db migrate -m "initial project schema"
python -m flask --app run.py db upgrade
python -m flask --app run.py db current
python -m flask --app run.py db history
```
Run `db init` only once, and only if no `migrations/` directory exists.
Review generated migration scripts before upgrading. Confirm every expected model table and foreign key is represented.
For later model changes:
```bash
python -m flask --app run.py db migrate -m "describe schema change"
python -m flask --app run.py db upgrade
```
Rollback one revision if required:
```bash
python -m flask --app run.py db downgrade
```
Do not run destructive schema commands against production or your important project database without a backup.

## 5. Model registration checklist
The Sprint 2 project requirements refer to these model areas:
- asset
- sensor
- reading
- window_feature
- alert
- failure_event
- model_version

Also include any additional models actually present in your project (for example work orders). A model is included only when its module is imported and its class is registered with the same SQLAlchemy metadata used by the app.

## 6. Postman
Import:
`postman/MFG-CP-05_S2-T30.postman_collection.json`

Set collection variable `baseUrl` to `http://127.0.0.1:5000`.
The collection includes eight core requests:
1. Health check
2. List assets
3. Get asset health
4. Submit sensor reading
5. List alerts
6. Confirm alert
7. Mark alert as false alarm
8. List sensor health

The URLs follow the known Sprint 2 API route conventions. Confirm route names and request bodies against your actual registered Flask URL map before final evaluation.

## 7. Verification
Run:
```bash
python -m flask --app run.py routes
python -m flask --app run.py db current
pytest -v
```
In MySQL Workbench:
```sql
USE condition_db;
SHOW TABLES;
```
Expected application tables depend on your actual models; also expect `alembic_version` after a successful migration.

## 8. Git safety
Check before staging:
```bash
git status --short
```
Ensure `.env` is ignored and is not staged:
```bash
git check-ignore -v .env
```
Then stage the intended project files:
```bash
git add .env.example .gitignore README.md docs postman migrations
git status
git commit -m "S2-T30: Add Flask-Migrate, environment config, Postman collection and API documentation"
git push
```
Adjust paths to the files actually changed in your project. Never use `git add .` blindly if `.env` might be tracked.
