# MFG-CP-05: Predictive Maintenance & Condition Monitoring

## Project Overview

- **Project ID:** MFG-CP-05
- **Domain:** Manufacturing
- **Sub-domain:** Maintenance & Asset Management
- **Process Area:** Plant Reliability & Asset Care
- **Sprint:** Sprint 1
- **POD:** 17

## Problem Statement

Equipment condition is judged by operators and occasional inspections, so bearing and motor deterioration is found only when machines fail. Vibration and temperature data are collected but not analysed.

Unplanned failures cause expensive downtime, secondary damage and safety risk.

## Business Objectives

- Monitor condition indicators on critical assets continuously.
- Generate maintenance work before failure based on condition trends.

## Project Scope

Develop a Python-based command-line application for predictive maintenance and condition monitoring as part of Sprint-1.

The application will be developed incrementally according to the company-provided User Story, Business Requirements Document and Technical Design Document.

## Repository Structure

```text
condition-monitoring/
    ingest/
    features/
    detection/
    budget/
    workorders/
    models/
    api/
    tests/
    data/
    README.md
    .gitignore
```

## Folder Responsibilities

| Folder | Responsibility |
|---|---|
| ingest | Sensor data ingestion and validation |
| features | Feature window calculations |
| detection | Threshold alerts, anomaly detection and sensor health |
| budget | False alarm management |
| workorders | Maintenance work order generation |
| models | Data models, model training and evaluation |
| api | Reserved for future sprint implementation |
| tests | Automated tests |
| data | Dataset and simulator resources |

## Project Progress
## Day 3 – Configuration Management

### Task: Create `config.py` with Application Settings

**Description:**

Created a `config.py` file to manage the application configuration settings required for the Condition Monitoring System.

### Work Completed

- Created `config.py` to centralize application configuration.
- Added the following configuration parameters:
  - `DATABASE_URL` – Database connection URL.
  - `VIB_LIMIT_CLASS_II` – Vibration threshold for Class II.
  - `VIB_LIMIT_CLASS_I` – Vibration threshold for Class I.
  - `TEMP_LIMIT_C` – Maximum temperature limit in Celsius.
  - `ANOMALY_SCORE` – Threshold for anomaly detection.
  - `SILENT_MINUTES` – Time limit for detecting silent conditions.
  - `STUCK_MINUTES` – Time limit for detecting stuck conditions.
  - `FALSE_ALARM_BUDGET_WEEK` – Weekly false alarm budget.
- Configured default values based on TDD Section 19.
- Kept sensitive information and secrets in the `.env` file instead of hardcoding them in the source code.

### Outcome

Successfully organized application settings in a centralized configuration file, making the system easier to maintain, configure, and manage across different environments.