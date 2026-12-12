# W4D1 – S2-T01
# Flask Basics & HTTP Essentials

## 1. Introduction to Flask

**Flask** is a lightweight Python web framework used to develop web applications and REST APIs.

**Why Flask?**
- To develop backend applications.
- To create REST APIs.
- To handle client requests.
- To connect applications with databases.

## 2. Client and Server

- **Client:** Sends requests to the server.
- **Server:** Processes requests and sends responses.

Example: A frontend application requests machine details from our Flask backend.

## 3. HTTP (Hypertext Transfer Protocol)

HTTP is a communication protocol that allows clients and servers to exchange information.

An HTTP request contains:
- Method
- URL
- Headers
- Body (if required)

An HTTP response contains:
- Status code
- Headers
- Response body

## 4. HTTP Methods

| Method | Purpose |
|---|---|
| GET | Retrieve data |
| POST | Create data |
| PUT | Replace/update data |
| PATCH | Partially update data |
| DELETE | Remove data |

## 5. API and REST API

**API:** Application Programming Interface. It allows two applications to communicate.

**REST API:** An API that follows REST architectural principles and commonly uses HTTP methods and JSON for communication.

## 6. Flask Routes

A route connects a URL to a Python function.

Example:

```python
@app.route("/hello")
def hello():
    return "Hello World"
```

When a client visits `/hello`, Flask executes the hello function.

## 7. JSON

JSON stands for JavaScript Object Notation.

It is a lightweight format used to exchange data between applications.

Example:

```json
{
    "asset_id": "M-101",
    "temperature": 75.5
}
```

## 8. Important Flask Functions

| Function | Purpose |
|---|---|
| request.get_json() | Reads incoming JSON data |
| jsonify() | Returns a JSON response |
| request.method | Identifies the HTTP method |

## 9. HTTP Status Codes

| Status | Meaning |
|---|---|
| 200 | OK |
| 201 | Created |
| 202 | Accepted |
| 400 | Bad Request |
| 404 | Not Found |
| 409 | Conflict |
| 422 | Unprocessable Content |
| 500 | Internal Server Error |

## 10. Input Validation

Input validation means checking whether the received data is correct before processing it.

Example: Checking whether required fields such as asset_id and sensor_id are present.

## 11. Postman

Postman is an API testing tool used to:
- Send HTTP requests.
- Test GET and POST endpoints.
- Send JSON data.
- Verify responses and status codes.
- Save API collections.

## 12. How Flask Works

1. Client sends an HTTP request.
2. Flask receives the request.
3. Flask identifies the matching route.
4. Python function processes the request.
5. Flask returns an HTTP response.

## 13. Application in MFG-CP-05

In our Predictive Maintenance & Condition Monitoring project, Flask provides backend APIs for machine monitoring.

Examples:

- POST /api/v1/readings – Submit sensor readings.
- GET /api/v1/assets/{asset_id}/health – Retrieve machine health.
- GET /api/v1/alerts – Retrieve machine alerts.
- POST /api/v1/failures – Record machine failures.

## 14. Personal Learning Summary

Today, I learned the fundamentals of Flask and HTTP communication. I understood how clients and servers exchange information, how HTTP methods are used, and how JSON data is handled in Flask.

I also learned about API routes, input validation, HTTP status codes and API testing using Postman.

These concepts provide the foundation for developing REST APIs in our MFG-CP-05 project.

## 15. Quick Revision

- Flask – Python web framework.
- HTTP – Communication protocol.
- API – Application communication interface.
- REST – Architectural style for APIs.
- JSON – Data exchange format.
- Route – Connects URL to function.
- GET – Retrieve.
- POST – Create.
- PUT – Update/replace.
- DELETE – Remove.
- Postman – API testing tool.
