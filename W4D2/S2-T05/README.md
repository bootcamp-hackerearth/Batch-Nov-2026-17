# S2-T05 – Blueprints & the App Factory

## Goal
Create an app package with `create_app()`, a Students Blueprint at `/api/students`, and environment-based configuration.

## Step 1 – Open in VS Code
Extract this ZIP and open the `S2-T05_Blueprints_App_Factory` folder in VS Code.

## Step 2 – Create a virtual environment (Windows)
```bash
python -m venv .venv
```
PowerShell:
```powershell
.venv\Scripts\Activate.ps1
```
Git Bash:
```bash
source .venv/Scripts/activate
```

## Step 3 – Install dependencies
```bash
python -m pip install -r requirements.txt
```

## Step 4 – Environment configuration
A local `.env` is included for practice and excluded from Git. For a fresh setup, copy `.env.example` to `.env` and set a local `SECRET_KEY`.

## Step 5 – Run
```bash
python run.py
```
Keep the terminal running. Base URL: `http://127.0.0.1:5000`.

## Step 6 – Test in Postman
Import `postman/S2-T05_Blueprints_App_Factory.postman_collection.json`.

| Method | URL | Expected |
|---|---|---|
| GET | `http://127.0.0.1:5000/` | 200 OK |
| GET | `http://127.0.0.1:5000/api/students` | 200 OK |
| POST | `http://127.0.0.1:5000/api/students` | 201 Created |
| POST invalid JSON fields | `http://127.0.0.1:5000/api/students` | 400 Bad Request |

For the successful POST, use Body → raw → JSON:
```json
{
  "name": "Kumar",
  "age": 22
}
```
For validation, use:
```json
{
  "name": "",
  "age": -1
}
```
Set `Content-Type: application/json`.

## Step 7 – Understand the files
- `run.py`: starts the Flask app.
- `app/__init__.py`: creates the app and registers the Blueprint.
- `app/config.py`: configuration classes read environment variables.
- `app/students/__init__.py`: creates the Students Blueprint.
- `app/students/routes.py`: GET and POST student endpoints.

## Step 8 – Capture evidence
Create `screenshots/` and save:
1. VS Code folder structure.
2. Flask server running.
3. GET students response (200).
4. POST student response (201).
5. Invalid POST response (400).
6. Postman collection imported.

