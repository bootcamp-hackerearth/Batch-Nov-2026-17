# S2-T01 — Flask Basics and HTTP Essentials

**Sprint:** 2  
**Week:** 4  
**Day:** 1  
**Task Type:** Foundation Learning  
**Capstone:** MFG-CP-05 — Predictive Maintenance and Condition Monitoring

## 1. Objective

To understand the fundamentals of Flask, client-server architecture, HTTP communication, API endpoints, JSON data exchange and HTTP status codes required for backend application development.

## 2. Key Learning Concepts

### 2.1 Flask and Client-Server Architecture

Flask is a lightweight Python web framework used to develop web applications and REST APIs. It provides routing, request handling and response generation.

In client-server architecture, the client sends a request to the server. The server processes the request, executes the required business logic and returns a response.

In our capstone, Flask will connect the existing Python predictive maintenance logic with the frontend and database.

### 2.2 HTTP Request and Response

HTTP stands for Hypertext Transfer Protocol. It defines how clients and servers communicate.

An HTTP request consists of:

- HTTP method
- URL
- Headers
- Request body, when required

An HTTP response consists of:

- Status code
- Response headers
- Response body

The frontend uses HTTP requests to communicate with the Flask backend.

### 2.3 Routing and HTTP Methods

Routing maps a URL to a specific Python function in Flask.

Common HTTP methods include:

| Method | Purpose |
|---|---|
| GET | Retrieve existing information |
| POST | Submit data or create a resource |
| PUT | Replace an existing resource |
| PATCH | Partially update a resource |
| DELETE | Remove a resource |

GET and POST are the primary methods covered in today's practical exercise.

### 2.4 JSON and Input Validation

JSON stands for JavaScript Object Notation. It is a lightweight data format used to exchange structured information between applications.

Flask provides `request.get_json()` to access incoming JSON data and `jsonify()` to generate JSON responses.

Input validation ensures that missing, incorrect or duplicate data is not accepted by the application.

### 2.5 HTTP Status Codes

HTTP status codes communicate the result of a request.

| Status Code | Meaning |
|---|---|
| 200 | OK |
| 201 | Created |
| 202 | Accepted |
| 400 | Bad Request |
| 404 | Not Found |
| 405 | Method Not Allowed |
| 409 | Conflict |
| 415 | Unsupported Media Type |
| 422 | Unprocessable Content |
| 500 | Internal Server Error |

## 3. Important Flask Components

| Component | Purpose |
|---|---|
| Flask | Creates the application instance |
| app.py | Contains the Flask application code |
| @app.route() | Maps URLs to Python functions |
| request | Provides access to incoming request data |
| jsonify() | Generates JSON responses |
| flask run | Starts the development server |
| requirements.txt | Records project dependencies |
| .venv | Provides an isolated Python environment |

## 4. Application to MFG-CP-05

Flask will be used to expose the predictive maintenance system's business logic through REST API endpoints.

The backend will support operations such as:

- Receiving sensor readings.
- Retrieving machine health information.
- Displaying generated alerts.
- Recording equipment failures.
- Confirming alerts and generating work orders.
- Initiating model training and retrieving evaluation metrics.

## 5. Practical Capstone Example

A sensor reading can be submitted to the backend using the following HTTP request:

**Method:** POST

**Endpoint:** `/api/v1/readings`

**Content-Type:** application/json

Request body:

```json
[
  {
    "sensor_id": "S001",
    "ts": "2026-12-09T10:00:00Z",
    "value": 7.2
  }
]
```

The backend receives the request, validates the sensor identifier and reading, and processes the submitted data.

An example successful response is:

**Status:** 202 Accepted

```json
{
  "accepted": 1,
  "invalid": 0
}
```

This demonstrates how Flask can connect sensor data ingestion with the existing predictive maintenance business logic.