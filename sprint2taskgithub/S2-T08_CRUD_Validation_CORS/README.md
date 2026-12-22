# S2-T08 – CRUD APIs, Validation & CORS

## Goal
Build a beginner-friendly Flask Student CRUD API using an in-memory list, validate incoming JSON, return JSON errors, enable CORS for `http://localhost:5001`, and test the endpoints with Postman.

## 1. Open the project
Extract this ZIP. Open the extracted `S2-T08_CRUD_Validation_CORS` folder in VS Code.

## 2. Create and activate a virtual environment (Windows)

```bash
python -m venv .venv
.venv\Scripts\activate
```

## 3. Install packages

```bash
pip install -r requirements.txt
```

## 4. Run the API

```bash
python run.py
```

Keep this terminal running. Base URL: `http://127.0.0.1:5000`.

## 5. Test in Postman

Import `postman/S2-T08_Student_CRUD.postman_collection.json`.

The collection uses `base_url = http://127.0.0.1:5000`.

| Method | URL | Purpose | Expected status |
|---|---|---|---:|
| GET | `/api/students` | List students | 200 |
| GET | `/api/students/1` | Get one student | 200 |
| POST | `/api/students` | Create student | 201 |
| PUT | `/api/students/1` | Update student | 200 |
| DELETE | `/api/students/2` | Delete student | 200 |
| POST | `/api/students` with missing/invalid fields | Validation failure | 400 |
| GET | `/api/students/999` | Missing student | 404 |
| POST | duplicate email | Duplicate check | 409 |

For POST and PUT, select **Body → raw → JSON** and use:

```json
{
  "name": "Kavin",
  "email": "kavin@example.com",
  "age": 22
}
```

For a validation test, try:

```json
{
  "name": "",
  "email": "wrong-email",
  "age": "twenty"
}
```
