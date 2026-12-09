# Repository structure from TDD section 20

```text
condition-monitoring/
├── ingest/             readings.py, validity.py (F-01, R-08)
├── features/           windows.py (F-02)
├── detection/
│   ├── thresholds.py   F-03, R-01, R-02
│   ├── anomaly.py      F-04, R-03
│   └── health.py       F-06, R-04
├── budget/             false_alarms.py (F-05, R-05)
├── workorders/         create.py (F-07, R-06)
├── models/             train.py, evaluate.py (F-08, R-07)
├── api/
├── tests/              T-01 to T-08
└── data/               bearing dataset description and loader
```

The integrated Sprint 1 trainee version also contains a CLI, JSON storage,
typed value objects and docs. The TDD's production stack (Java/Spring,
PostgreSQL/TimescaleDB, OPC UA/MQTT and Kafka) is a separate target architecture.
