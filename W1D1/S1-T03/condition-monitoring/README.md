# Predictive Maintenance & Condition Monitoring

## Problem Statement

Manufacturing plants depend on the continuous operation of critical machines and equipment. Unexpected equipment failures can interrupt production, increase maintenance costs, and affect production continuity.

Traditional maintenance may identify problems only after equipment performance has degraded or a failure has occurred. Without timely monitoring of machine-condition data, early warning signs such as rising vibration and temperature may be missed. Sensor failures can also create gaps in monitoring, while excessive false alarms can reduce trust in the alert system.

This project aims to develop a Predictive Maintenance and Condition Monitoring capability that collects vibration, temperature, and current readings from industrial assets, analyses trends, detects threshold breaches and anomalies, monitors sensor health, and raises condition alerts. Confirmed alerts can be converted into maintenance work orders. Model performance is evaluated using measures such as precision, recall, and lead time before failure.

The overall objective is to support earlier maintenance decisions, reduce unexpected equipment downtime, and improve production continuity.

## Repository Structure

The repository structure follows Section 20 of the Technical Design Document (TDD).

- `ingest/` — sensor reading ingestion and validity checks (F-01)
- `features/` — feature calculation over time windows (F-02)
- `detection/` — threshold alerts, anomaly detection, and sensor health (F-03, F-04, F-06)
- `budget/` — false-alarm budget handling (F-05)
- `workorders/` — maintenance work-order creation (F-07)
- `models/` — model training and evaluation (F-08)
- `api/` — API implementation
- `tests/` — tests for scenarios T-01 to T-08
- `data/` — bearing dataset description and data loader

## Status

This commit establishes the initial repository structure and problem statement. Implementation and dataset details will be added in subsequent tasks.
