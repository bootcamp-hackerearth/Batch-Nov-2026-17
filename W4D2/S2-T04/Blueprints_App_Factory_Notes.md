# S2-T04 – Flask Blueprints & Application Factory

## 1. What is a Flask Blueprint?

A Blueprint is used to organize Flask application routes into separate modules.

**Why do we use it?**
- Keeps code organized.
- Separates different features.
- Makes large applications easier to maintain.
- Allows multiple developers to work on different modules.

**Example:**

```python
from flask import Blueprint

assets_bp = Blueprint("assets", __name__)

@assets_bp.route("/assets")
def get_assets():
    return {"message": "Asset list"}
```

## 2. What is an Application Factory?

An Application Factory is a function that creates and configures a Flask application.

It commonly uses a function called `create_app()`.

**Why do we use it?**
- Creates the Flask application in one place.
- Supports different configurations.
- Makes testing easier.
- Helps register multiple Blueprints.

**Example:**

```python
from flask import Flask

def create_app():
    app = Flask(__name__)
    return app
```

## 3. What is Blueprint Registration?

Blueprint registration connects a Blueprint to the main Flask application.

**Example:**

```python
app.register_blueprint(
    assets_bp,
    url_prefix="/api/v1"
)
```

The route `/assets` becomes `/api/v1/assets`.

## 4. Where are they used in MFG-CP-05?

In our Predictive Maintenance project:

- `assets` Blueprint handles asset-related APIs.
- `sensors` Blueprint handles sensor-related APIs.
- `readings` Blueprint handles sensor reading APIs.
- `alerts` Blueprint handles alert-related APIs.

The Application Factory registers these Blueprints and configures the application.
