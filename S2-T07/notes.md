# S2-T07 – CRUD APIs, Validation & CORS

## 1. Core Concepts

### CRUD APIs

CRUD stands for Create, Read, Update and Delete. These operations allow clients to manage resources through HTTP requests.

| Operation | HTTP Method | Example |
|---|---|---|
| Create | POST | Add a student |
| Read | GET | Retrieve student details |
| Update | PUT | Update student details |
| Delete | DELETE | Remove a student |

### Input Validation

Input validation checks whether incoming data meets the required conditions before processing it.

For example, a student's name must not be empty, and age must be a positive integer.

### HTTP Status Codes

Status codes communicate the result of an API request.

| Code | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Resource created |
| 204 | Successful request with no response body |
| 400 | Invalid request |
| 404 | Resource not found |
| 405 | Method not allowed |
| 415 | Unsupported media type |
| 500 | Internal server error |

### JSON Error Handling

JSON error handlers return structured and understandable error messages instead of default HTML error pages. This helps clients identify and handle errors consistently.

### CORS

Cross-Origin Resource Sharing allows browser applications from approved origins to access API responses.

For example, a frontend running on localhost:5001 can access a Flask API running on localhost:5000 when CORS is configured appropriately.

## 2. Key Flask Components

| Component | Purpose |
|---|---|
| Flask | Creates the application |
| request.get_json() | Reads incoming JSON data |
| jsonify() | Returns JSON responses |
| Route decorators | Define API endpoints |
| errorhandler() | Handles HTTP errors |
| Flask-Cors | Configures cross-origin access |

## 3. Application in MFG-CP-05

In the Predictive Maintenance and Condition Monitoring project:

- REST APIs allow clients to retrieve assets, submit sensor readings and manage alerts.
- Validation prevents malformed measurements and invalid sensor references.
- JSON error handlers communicate API failures consistently.
- CORS enables communication between the frontend and backend.

### Practical Example

When a sensor reading is submitted, the backend validates the sensor ID, timestamp and measurement value before processing it. Unknown sensor references are rejected with HTTP 422, as specified in the project API requirements.
