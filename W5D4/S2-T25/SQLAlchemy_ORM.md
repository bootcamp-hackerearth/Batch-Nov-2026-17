# S2-T25 – SQLAlchemy ORM Models & CRUD in Flask (Foundation)

## Goal
Understand ORM, models, relationships, sessions, and CRUD before the hands-on task.

## 1. What is SQLAlchemy?
SQLAlchemy is a Python library that lets a Flask application work with relational databases using Python objects and SQL expressions.

## 2. What is ORM?
ORM means Object Relational Mapping. It maps Python classes to database tables and Python objects to table rows.

- Class → Table
- Object → Row
- Attribute → Column

## 3. What is a Model?
A model is a Python class that represents a database table.

Example:
```python
class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
```

## 4. What is a Primary Key?
A primary key uniquely identifies each row in a table.

## 5. What is a Foreign Key?
A foreign key references a key in another table and connects related records.

## 6. What is a Relationship?
A relationship lets us navigate between related model objects in Python. A foreign key stores the database link; `db.relationship()` provides the ORM-side navigation.

## 7. One-to-Many relationship
One Author can have many Books. Each Book belongs to one Author.

```python
class Author(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    books = db.relationship("Book", back_populates="author")

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey("author.id"), nullable=False)
    author = db.relationship("Author", back_populates="books")
```

## 8. What is a Session?
A SQLAlchemy session manages a group of database operations. It tracks changes and coordinates inserts, updates, and deletes.

## 9. CRUD operations

| Operation | SQLAlchemy example | Meaning |
|---|---|---|
| Create | `db.session.add(book)` then `db.session.commit()` | Insert |
| Read | `Book.query.get(book_id)` | Fetch |
| Update | change `book.title`, then commit | Modify |
| Delete | `db.session.delete(book)` then commit | Remove |

For modern SQLAlchemy 2.x, prefer `db.session.get(Book, book_id)` for primary-key lookup.

## 10. Commit and Rollback
- `commit()` saves pending changes to the database.
- `rollback()` cancels the current uncommitted transaction after an error.

## 11. Flask API flow
Client/Postman → Flask route → validate request → ORM model/session → MySQL → JSON response.

