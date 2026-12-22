# Postman Requests

Base URL: `http://127.0.0.1:5000`

| Method | URL | Expected |
|---|---|---|
| GET | `/api/books` | 200 |
| GET | `/api/books/1` | 200 if seeded/created |
| POST | `/api/books` | 201 |
| PUT | `/api/books/1` | 200 if book exists |
| DELETE | `/api/books/1` | 200 if book exists |
| GET | `/api/authors` | 200 |
| GET | `/api/members` | 200 |

For POST/PUT, select Body → raw → JSON:
```json
{"title":"Flask ORM Basics","author_id":1}
```
