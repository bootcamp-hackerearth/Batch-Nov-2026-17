import os
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv

load_dotenv()
db = SQLAlchemy()

class Author(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    books = db.relationship("Book", back_populates="author", cascade="all, delete-orphan")

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey("author.id"), nullable=False)
    author = db.relationship("Author", back_populates="books")

class Member(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), nullable=False, unique=True)

def book_json(book):
    return {"id": book.id, "title": book.title, "author_id": book.author_id,
            "author": book.author.name if book.author else None}

def create_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    if not app.config["SQLALCHEMY_DATABASE_URI"]:
        raise RuntimeError("Set DATABASE_URL in your .env file.")
    db.init_app(app)

    @app.get("/api/books")
    def list_books():
        return jsonify([book_json(b) for b in db.session.execute(db.select(Book).order_by(Book.id)).scalars()])

    @app.get("/api/books/<int:book_id>")
    def get_book(book_id):
        book = db.session.get(Book, book_id)
        if book is None:
            return jsonify({"error": "Book not found"}), 404
        return jsonify(book_json(book))

    @app.post("/api/books")
    def create_book():
        data = request.get_json(silent=True) or {}
        title = data.get("title")
        author_id = data.get("author_id")
        if not isinstance(title, str) or not title.strip() or not isinstance(author_id, int):
            return jsonify({"error": "title and integer author_id are required"}), 400
        if db.session.get(Author, author_id) is None:
            return jsonify({"error": "Author not found"}), 404
        book = Book(title=title.strip(), author_id=author_id)
        db.session.add(book)
        db.session.commit()
        return jsonify(book_json(book)), 201

    @app.put("/api/books/<int:book_id>")
    def update_book(book_id):
        book = db.session.get(Book, book_id)
        if book is None:
            return jsonify({"error": "Book not found"}), 404
        data = request.get_json(silent=True) or {}
        title = data.get("title")
        author_id = data.get("author_id")
        if not isinstance(title, str) or not title.strip() or not isinstance(author_id, int):
            return jsonify({"error": "title and integer author_id are required"}), 400
        if db.session.get(Author, author_id) is None:
            return jsonify({"error": "Author not found"}), 404
        book.title = title.strip()
        book.author_id = author_id
        db.session.commit()
        return jsonify(book_json(book))

    @app.delete("/api/books/<int:book_id>")
    def delete_book(book_id):
        book = db.session.get(Book, book_id)
        if book is None:
            return jsonify({"error": "Book not found"}), 404
        db.session.delete(book)
        db.session.commit()
        return jsonify({"message": "Book deleted", "id": book_id})

    @app.get("/api/authors")
    def list_authors():
        authors = db.session.execute(db.select(Author).order_by(Author.id)).scalars()
        return jsonify([{"id": a.id, "name": a.name, "book_count": len(a.books)} for a in authors])

    @app.get("/api/members")
    def list_members():
        members = db.session.execute(db.select(Member).order_by(Member.id)).scalars()
        return jsonify([{"id": m.id, "name": m.name, "email": m.email} for m in members])

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
