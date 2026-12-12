# S2-T02 – Flask Basics & HTTP Essentials

## Objective
Practice Flask basics, HTTP GET and POST methods, JSON requests and responses,
input validation, HTTP status codes, and Postman testing.

## Files
- `app.py` – Flask practice application.
- `requirements.txt` – Python dependency.
- `postman/Flask_HTTP_Practice.postman_collection.json` – Importable Postman collection.

## 1. Install dependencies
Run these commands from this folder:

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
```

For Windows Command Prompt, activate with:
```bat
.venv\Scripts\activate
```

## 2. Start the server
```bash
flask --app app run --debug
```

Server: `http://127.0.0.1:5000`

## 3. Endpoints

| Method | URL | Purpose | Expected status |
|---|---|---|---|
| GET | `/` | Home route | 200 |
| GET | `/hello` | Hello route | 200 |
| GET | `/api/students` | Retrieve students | 200 |
| POST | `/api/students` | Create student | 201 valid; 400 invalid |

### Valid POST JSON
```json
{
  "name": "Bhupathi",
  "age": 22
}
```

### Invalid name example
```json
{
  "age": 22
}
```
Expected: `400 Bad Request`.

### Invalid age example
```json
{
  "name": "Bhupathi",
  "age": -5
}
```
Expected: `400 Bad Request`.

## 4. Postman
1. Open Postman and choose **Import**.
2. Import `postman/Flask_HTTP_Practice.postman_collection.json`.
3. Start the Flask server.
4. Send all six requests in the collection.
5. Verify the response body and HTTP status code.

The collection contains Home, Hello, Get Students, Create Student - Valid,
Create Student - Invalid Name, and Create Student - Invalid Age.

