# S2-T29 Practice API

Base URL: `http://127.0.0.1:5000/api/v1`

| Method | Endpoint | Description | Success |
|---|---|---|---|
| GET | `/health` | Check API status | 200 |
| GET | `/assets` | List assets | 200 |
| POST | `/assets` | Create an asset | 201 |
| GET | `/assets/{asset_id}` | Retrieve one asset | 200 |

## Create asset

Request: `POST /assets`

```json
{
  "asset_code": "T29-A001",
  "name": "Practice Motor"
}
```

Required fields: `asset_code`, `name`.

Responses:
- `201 Created`: asset created.
- `400 Bad Request`: a required field is missing.
- `409 Conflict`: duplicate asset code or database constraint conflict.

## Get asset

Request: `GET /assets/1`

- `200 OK`: asset returned.
- `404 Not Found`: asset ID does not exist.

## Health check

Request: `GET /health`

Example response:

```json
{
  "status": "ok",
  "service": "S2-T29 migration practice"
}
```

## Database configuration
Set `DATABASE_URL` in the local `.env` file. Do not publish credentials. This guided app uses the separate `s2_t29_migration_practice` database.
