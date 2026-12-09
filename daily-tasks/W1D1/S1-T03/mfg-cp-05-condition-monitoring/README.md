# MFG-CP-05 – Predictive Maintenance & Condition Monitoring

## Problem
Unexpected changes in machine vibration, bearing temperature and motor current can lead to equipment downtime. This CLI project records sensor readings, detects abnormal conditions and supports maintenance follow-up.

## Sprint 1 features
- F-01: Sensor reading ingestion and validation
- F-02: One-hour rolling features
- F-03: Persistent vibration and temperature threshold alerts
- F-04: Per-asset Isolation Forest training and anomaly alerts
- F-05: Weekly false-alarm budget
- F-06: Silent and stuck sensor detection
- F-07: Corrective work orders for confirmed alerts
- F-08: Precision, recall and lead-time evaluation

## Run
```bash
python -m pip install -r requirements.txt
python -m pytest -q
python main.py
```

Copy `.env.example` to `.env` for local configuration. `.env` and generated data are ignored by Git. Local Sprint 1 records are stored as JSON in `data/`.
