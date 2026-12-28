# Sprint 1 Carry-over Log

Sprint 1 is deliberately limited to the basic Python CLI and F-01 database-reading demonstration plus CSV persistence. The remaining functional requirements are carried into Sprint 2 and implemented through the shared service layer.

| Requirement | Sprint 1 status | Planned/completed Sprint 2 work |
|---|---|---|
| F-01 Read readings | Implemented in CLI; valid/invalid readings counted | API reading query and DB-backed rule run |
| F-02 Threshold rule | Carried over | Implemented in `app/services/rules.py` |
| F-03 Trend rule | Carried over | Implemented in `app/services/rules.py` |
| F-04 Alert review | Carried over | Confirm and false-alarm API + CLI |
| F-05 Work orders | Carried over | Shared maintenance service and `work_order` table |
| F-06 Sensor health | Carried over | Shared health service and API |
| F-07 Detection summary | Carried over | Shared report service and API |

The CLI and API use the same database and service functions; Sprint 2 does not fork or duplicate Sprint 1 business logic.
