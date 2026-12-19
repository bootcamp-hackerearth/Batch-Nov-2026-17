# S2-T28 -- Flask-Migrate & Sprint 2 Project Completion

## Foundation / Learning Task

### Task objective

Understand the core concepts of Flask-Migrate and database migrations,
then prepare brief personal notes before starting the hands-on
implementation.

## 1. What is Flask-Migrate?

Flask-Migrate is a Flask extension used to manage database schema
changes in a Flask application. It uses Alembic to create and apply
migration scripts.

## 2. What is a database migration?

A database migration is a controlled change to the database structure,
such as creating a table, adding a column, or changing a constraint,
while preserving existing data where possible.

## 3. What is Alembic?

Alembic is a database migration tool for SQLAlchemy. Flask-Migrate
provides Flask commands that use Alembic behind the scenes.

## 4. What is Flask-SQLAlchemy?

Flask-SQLAlchemy integrates SQLAlchemy with Flask. It lets us define
database tables as Python model classes and perform database operations
using the ORM.

## 5. Important Flask-Migrate commands

  ----------------------------------------------------------------------------------
  Command                                        Purpose
  ---------------------------------------------- -----------------------------------
  `flask --app run.py db init`                   Creates the `migrations/` folder.
                                                 Usually run once when setting up
                                                 migrations.

  `flask --app run.py db migrate -m "message"`   Detects model changes and generates
                                                 a migration script.

  `flask --app run.py db upgrade`                Applies pending migrations to the
                                                 database.

  `flask --app run.py db downgrade`              Reverts the latest migration step,
                                                 if the migration supports it.

  `flask --app run.py db current`                Shows the current database
                                                 revision.

  `flask --app run.py db history`                Shows the migration history.

  `flask --app run.py db heads`                  Shows the latest revision heads.
  ----------------------------------------------------------------------------------

> Important: `db migrate` generates a migration script; it does not
> apply the change to the database. Review the generated script before
> running `db upgrade`.
