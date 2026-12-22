# S2-T26 – SQLAlchemy ORM Models & CRUD in Flask

## Important
This is a separate practice project using the MySQL database `s2_t26_library_practice`. It does not use the main `condition_monitoring` database.

## Run
1. In MySQL Workbench, open and execute `sql/01_create_practice_database.sql`.
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/Scripts/activate
   ```
3. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env` and enter your local MySQL credentials.
5. Create tables and seed sample authors/members:
   ```bash
   python seed.py
   ```
6. Start Flask:
   ```bash
   python app.py
   ```

## Postman
Import `postman/S2-T26_SQLAlchemy_ORM_CRUD.postman_collection.json` (select the JSON file, not the ZIP/folder).

## Endpoints
- GET `/api/books`
- GET `/api/books/<id>`
- POST `/api/books`
- PUT `/api/books/<id>`
- DELETE `/api/books/<id>`
- GET `/api/authors`
- GET `/api/members`

## Note
SQLAlchemy creates the three tables from the model classes when `seed.py` calls `db.create_all()`. The SQL file creates/selects the database; table definitions are maintained in `app.py` models.
