# Revised BRD Traceability

| Requirement | Shared implementation | Sprint 1 CLI | Sprint 2 API |
|---|---|---|---|
| F-01 Read readings | `app/services/rules.py` validation + SQL query | Menu 2 | `GET /api/assets/{asset_id}/readings` |
| F-02 Threshold rule | `app/services/rules.py::run_rules` | Menu 3 | `POST /api/rules/run` |
| F-03 Trend rule | `app/services/rules.py::run_rules` | Menu 3 | `POST /api/rules/run` |
| F-04 Alert review | `app/services/maintenance.py` | Menus 5 and 6 | Confirm and false-alarm endpoints |
| F-05 Work orders | `app/services/maintenance.py`, `WorkOrder` | Menu 5 | Confirm endpoint |
| F-06 Sensor health | `app/services/health.py` | Menu 7 | `GET /api/health/sensors` |
| F-07 Detection summary | `app/services/reports.py` | Menu 8 | `GET /api/report/detection` |

The same service functions are called by the CLI and API. The API exposes the eight routes listed in the revised Sprint 2 evaluation matrix.
