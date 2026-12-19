# Day 17 (W4D2) – Blueprints & the App Factory
Task: S2-T05 | Date: 08-12-2026 | Branch: `day17-blueprints-factory` / `feature/app-factory`

## Plan
1. (30 min) Move code into an app package with `create_app()`
2. (30 min) Students blueprint under `/api/students`
3. (30 min) Config classes reading environment variables
4. (30 min) Verify URLs in Postman

## Structure
```
project/
  run.py
  config.py
  app/
    __init__.py       # create_app()
    students/
      __init__.py     # blueprint
      routes.py
```
```python
# config.py
import os
class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev")
class DevConfig(Config):
    DEBUG = True
class ProdConfig(Config):
    DEBUG = False
```
```python
# app/__init__.py
from flask import Flask

def create_app(config_object="config.DevConfig"):
    app = Flask(__name__)
    app.config.from_object(config_object)
    from .students.routes import students_bp
    app.register_blueprint(students_bp, url_prefix="/api/students")
    return app
```
```python
# app/students/routes.py
from flask import Blueprint, jsonify
students_bp = Blueprint("students", __name__)

@students_bp.get("/")
def list_students():
    return jsonify([]), 200
```
```python
# run.py
from app import create_app
app = create_app()
```

## Key points
- The app factory builds the app on demand, which makes testing and multiple configs easy.
- A blueprint groups related routes; `url_prefix` sets the shared path.
- Import blueprints inside `create_app` to avoid circular imports.

## Verify
`GET http://127.0.0.1:5000/api/students/` returns 200. Switching the config class changes behaviour (e.g. DEBUG).
