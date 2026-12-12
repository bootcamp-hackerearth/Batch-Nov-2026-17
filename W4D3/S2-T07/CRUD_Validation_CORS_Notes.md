# S2-T07 – CRUD APIs, Request Validation & CORS

## 1. CRUD APIs

### Definition
CRUD stands for Create, Read, Update and Delete. These are the four basic operations used to manage data in an application.

### Four CRUD Operations

| Operation | HTTP Method | Purpose |
|---|---|---|
| Create | POST | Add new data |
| Read | GET | Retrieve existing data |
| Update | PUT | Modify existing data |
| Delete | DELETE | Remove existing data |

### Examples

**1. POST – Create**
```http
POST /api/v1/assets
```
Used to add a new machine or asset.

**2. GET – Read**
```http
GET /api/v1/assets
```
Used to retrieve all assets.

**3. PUT – Update**
```http
PUT /api/v1/assets/M-101
```
Used to update the details of an existing asset.

**4. DELETE – Delete**
```http
DELETE /api/v1/assets/M-101
```
Used to delete an asset.

### Where CRUD is used in MFG-CP-05
CRUD operations help manage assets, sensors, readings, alerts and work orders.

---

## 2. Request Validation

### Definition
Request validation means checking the data sent by the client before processing or storing it in the database.

### Why is it important?
- Prevents invalid data from entering the database.
- Ensures required fields are provided.
- Checks the correct data type and format.
- Helps return meaningful error messages.

### Example

Suppose we want to create a new asset.

**Valid JSON Request:**
```json
{
  "asset_id": "M-104",
  "name": "Cooling Motor",
  "class": "II",
  "criticality": "A"
}
```

**Invalid JSON Request:**
```json
{
  "asset_id": "",
  "name": "",
  "class": "III"
}
```

The second request should be rejected because required fields are empty and the asset class is invalid.

### Common HTTP Status Codes

| Status Code | Meaning |
|---|---|
| 200 | Request successful |
| 201 | Data created successfully |
| 400 | Invalid request |
| 404 | Resource not found |
| 500 | Internal server error |

### Where validation is used in MFG-CP-05
Validation is used when adding assets, sensors, readings and work orders to ensure that the submitted data is correct.

---

## 3. CORS

### Definition
CORS stands for Cross-Origin Resource Sharing.

It is a browser security mechanism that controls whether a frontend application can access resources from a different origin.

### Why do we need CORS?

For example:

- Frontend: `http://localhost:5001`
- Backend: `http://localhost:5000`

These two applications use different ports, so they have different origins.

The browser may block frontend requests to the backend unless the backend allows that origin through CORS.

### Flask CORS Example

Install Flask-CORS:

```bash
pip install flask-cors
```

Python code:

```python
from flask_cors import CORS

CORS(
    app,
    resources={
        r"/api/*": {
            "origins": ["http://localhost:5001"]
        }
    }
)
```

### Where CORS is used in MFG-CP-05
CORS allows the frontend dashboard to communicate with the Flask backend API when they run on different origins.

---

