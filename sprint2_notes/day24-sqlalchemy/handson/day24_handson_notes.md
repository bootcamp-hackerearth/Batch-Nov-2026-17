# Day 24 (W5D4) – SQLAlchemy ORM Models & CRUD in Flask
Task: S2-T26 | Date: 17-12-2026 | Branch: `day24-sqlalchemy` / `feature/orm-models`

## Plan
1. (25 min) Install SQLAlchemy and PyMySQL; Book, Author, Member models
2. (30 min) One-to-many relationship
3. (45 min) Replace in-memory data in the Flask API with ORM CRUD
4. (20 min) Test every endpoint in Postman against MySQL

```bash
pip install flask-sqlalchemy sqlalchemy pymysql
```
```python
# config.py
SQLALCHEMY_DATABASE_URI = "mysql+pymysql://user:password@localhost/library_db"
```
```python
# app/extensions.py
from flask_sqlalchemy import SQLAlchemy
db = SQLAlchemy()
```
```python
# app/models.py
from .extensions import db

class Author(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    books = db.relationship("Book", backref="author", lazy=True)

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey("author.id"), nullable=False)

    def to_dict(self):
        return {"id": self.id, "title": self.title, "author_id": self.author_id}
```
```python
# in create_app(): db.init_app(app)
# CRUD pattern
book = Book(title=data["title"], author_id=data["author_id"])
db.session.add(book)
db.session.commit()                     # create
Book.query.all()                        # read all
db.get_or_404(Book, book_id)            # read one (Flask-SQLAlchemy 3)
book.title = "New"; db.session.commit() # update
db.session.delete(book); db.session.commit()  # delete
```

## Key points
- A model class maps to a table; an instance maps to a row.
- Nothing is saved until `db.session.commit()`; use `rollback()` on errors.
- `relationship` gives Python-side navigation (`author.books`); the `ForeignKey` creates the DB constraint.
- Never hard-code credentials; Day 25 moves them to `.env`.

## Verify
Postman create/list/get/update/delete, then confirm the rows in MySQL Workbench or the CLI.
