# MFG-CP-05 – Predictive Maintenance & Condition Monitoring

## 1. Project Overview

This project is a Python-based Command-Line Interface (CLI) application for predictive maintenance and condition monitoring in the manufacturing industry.

The application monitors critical manufacturing assets using sensor readings such as:

- Vibration (mm/s)
- Bearing Temperature (°C)
- Motor Current (A)

It identifies abnormal machine conditions and helps maintenance teams take action before equipment failures occur.

## 2. Problem Statement

Currently, equipment conditions are judged through manual inspections and occasional monitoring. Vibration and temperature readings are collected but are not properly analysed.

As a result, bearing and motor deterioration may only be identified after machine failure.

Unplanned equipment failures can cause:

- Production downtime
- Secondary equipment damage
- Increased maintenance costs
- Safety risks

This project aims to improve equipment monitoring by analysing sensor readings and identifying abnormal operating conditions.

## 3. Project Objectives

- Monitor condition indicators of critical manufacturing assets.
- Identify abnormal vibration and temperature readings.
- Generate condition alerts when thresholds are exceeded.
- Monitor sensor health.
- Generate maintenance work orders for confirmed alerts.
- Evaluate detection performance against recorded failures.

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3 | Application development |
| JSON | Data storage |
| CSV | Sensor data input |
| pytest | Unit testing |
| Git | Version control |
| GitHub | Source code management |

## 5. Application Type

This project is developed as a Command-Line Interface (CLI) application.

Users interact with the system through terminal-based menus and commands.

## 6. Project Structure

```text
condition-monitoring/
│
├── main.py
├── config.py
│
├── ingest/
│   ├── readings.py
│   └── validity.py
│
├── features/
│   └── windows.py
│
├── detection/
│   ├── thresholds.py
│   ├── anomaly.py
│   └── health.py
│
├── budget/
│   └── false_alarms.py
│
├── workorders/
│   └── create.py
│
├── models/
│   ├── train.py
│   └── evaluate.py
│
├── data/
├── tests/
├── README.md
└── .gitignore
```

## 7. Main Features

1. Asset and sensor management
2. Sensor data ingestion
3. Sensor reading validation
4. Condition feature calculations
5. Threshold-based alert detection
6. Anomaly detection
7. Sensor health monitoring
8. False alarm management
9. Maintenance work order generation
10. Model evaluation

## 8. Development Approach

The application will be developed incrementally by following the Sprint 1 learning topics and project backlog.

Only the concepts covered in Sprint 1 will be used in this implementation.

The project will be developed in small steps, with each feature implemented and tested before moving to the next stage.

## 9. Project Status

**Current Status:** Sprint 1 – Day 1 – Repository Setup

- [x] Project folder structure created
- [x] Initial README documentation created
- [x] `.gitignore` file created
- [ ] Configuration implementation
- [ ] Asset and sensor models
- [ ] Sensor reading implementation
- [ ] Condition monitoring implementation
- [ ] Alert and work order implementation
- [ ] Unit testing

## 10. How to Run the Project

The application is under development.

Once the initial implementation is completed, users will be able to run the application from the project directory using:

```powershell
python main.py
```

## 11. Repository

The project source code and development progress are maintained using Git and GitHub.