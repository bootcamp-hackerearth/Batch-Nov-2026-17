# S2-T25 – SQLAlchemy ORM Models and CRUD in Flask

- ORM maps Python classes to database tables and objects to rows.
- SQLAlchemy provides models, relationships and database queries.
- Flask-SQLAlchemy integrates SQLAlchemy with Flask.
- PyMySQL is a driver used to connect Python to MySQL.
- A one-to-many relationship connects one author to multiple books through a foreign key.
- CRUD operations create, read, update and delete database records.
- The database session tracks changes. commit() saves changes, rollback() reverses uncommitted changes and delete() removes a record.

## Application in MFG-CP-05
ORM models represent assets, sensors, readings, alerts and work orders in the MySQL database. Flask routes use the models to retrieve and update persistent records.
