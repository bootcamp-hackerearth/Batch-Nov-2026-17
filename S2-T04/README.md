# S2-T04 — Flask Blueprints and Application Factory

## Objective

To understand modular Flask application development using Blueprints, the application factory pattern, configuration classes and environment variables.

## Key Learning Concepts

### 1. Flask Blueprints

Blueprints organize related routes into separate modules. They help reduce code complexity and improve maintainability as an application grows.

A Blueprint is created using the Blueprint class and registered with the main Flask application using `register_blueprint()`.

### 2. Application Factory Pattern

An application factory is a function that creates, configures and returns a Flask application instance.

The `create_app()` function allows applications to be initialized with different configurations, making development and testing easier.

### 3. Python Application Packages

A Flask application can be organized as a Python package using an `__init__.py` file. Related functionality can be separated into individual modules instead of maintaining everything in a single file.

This improves code organization and separation of responsibilities.

### 4. Configuration Classes

Configuration classes centralize application settings and allow different configurations for development, testing and production.

Class inheritance can be used to share common settings between configurations.

### 5. Environment Variables

Environment variables allow application settings to be supplied externally. They are useful for managing secret keys, database connection details and environment-specific configurations without hardcoding sensitive information.

## Important Files and Framework Components

| Component | Purpose |
|---|---|
| `__init__.py` | Initializes the application package |
| `create_app()` | Creates and configures the Flask application |
| `Blueprint` | Groups related routes |
| `register_blueprint()` | Registers a Blueprint with the application |
| `url_prefix` | Adds a common URL prefix to Blueprint routes |
| `config.py` | Stores configuration classes |
| `app.config.from_object()` | Loads settings from a configuration class |
| `os.getenv()` | Retrieves environment variables |
| `.env` | Stores local environment configuration |
| `.gitignore` | Excludes sensitive and unnecessary files |

## Practical Capstone Example

In the Predictive Maintenance and Condition Monitoring system, related API endpoints can be organized into separate Blueprints.

For example, an Alerts Blueprint can manage:

- GET `/api/v1/alerts`
- POST `/api/v1/alerts/{alert_id}/confirm`
- POST `/api/v1/alerts/{alert_id}/false-alarm`

The application factory registers the Alerts Blueprint along with other resource Blueprints.

This allows alert-related functionality to be developed and maintained independently while remaining part of the same Flask application.
