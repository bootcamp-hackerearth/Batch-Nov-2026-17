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

### Day 1 - Repository Setup (S1-T03)

- Project repository structure prepared according to TDD Section 20.
- Problem statement and business objectives documented.
- Application implementation and functional testing are pending subsequent tasks.