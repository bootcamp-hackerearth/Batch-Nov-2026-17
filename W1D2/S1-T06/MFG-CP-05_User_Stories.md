# MFG-CP-05 – User Stories and Acceptance Criteria

**Day Code:** W1D2  
**Epic / Module:** W1D2 – Agile & Scrum Essentials – MFG-CP-05 Project Task  
**Task ID:** S1-T06  
**Project:** Predictive Maintenance & Condition Monitoring

## Project Goal

Monitor machine condition using sensor readings, identify abnormal behaviour and help the maintenance team plan corrective actions before equipment failure.

## F-01 – Sensor Data Ingestion
**User story:** As a Reliability Engineer, I want to collect sensor readings for each asset so that machine condition data is available.

**Acceptance criteria:**
1. Accept vibration, temperature and current readings.
2. Store sensor ID, asset ID, timestamp and value.
3. Validate readings and mark invalid values.

## F-02 – Feature Windows
**User story:** As a Reliability Engineer, I want to calculate features from recent readings so that machine behaviour can be monitored over time.

**Acceptance criteria:**
1. Use valid readings from the previous one-hour window.
2. Update the sliding window every ten minutes.
3. Calculate the six required vibration, temperature and current features.

## F-03 – Threshold Alerts
**User story:** As a Reliability Engineer, I want alerts when machine readings remain above their limits so that the team can investigate early.

**Acceptance criteria:**
1. Use vibration limits of 7.1 mm/s for Class II and 4.5 mm/s for Class I.
2. Use 85°C as the temperature limit.
3. Generate an alert after three consecutive windows exceed a limit.

## F-04 – Anomaly Model
**User story:** As a Reliability Engineer, I want the anomaly model to identify unusual machine patterns so that abnormal behaviour can be detected.

**Acceptance criteria:**
1. Score each feature window using the anomaly model.
2. Treat a score of 0.70 or above as anomalous.
3. Generate an alert after three consecutive anomalous windows.

## F-05 – False Alarm Budget
**User story:** As a Reliability Engineer, I want to track false alarms so that repeated unnecessary alerts can be reduced.

**Acceptance criteria:**
1. Allow false alarms to be recorded against an alert and asset.
2. Track the weekly count for each asset.
3. Flag when the configured budget of two false alarms is exceeded.

## F-06 – Sensor Health
**User story:** As a Maintenance Planner, I want to identify silent and stuck sensors so that faulty sensor data is not treated as normal.

**Acceptance criteria:**
1. Detect a silent sensor when no reading arrives for 30 minutes.
2. Detect a stuck sensor when its value remains unchanged for 60 minutes.
3. Show the affected sensor and its health status.

## F-07 – Work Orders
**User story:** As a Maintenance Planner, I want to create a work order from a confirmed alert so that maintenance action can be assigned and tracked.

**Acceptance criteria:**
1. Create a work order when an alert is confirmed.
2. Include the asset, alert, priority and required action.
3. Allow the work order status to be updated.

## F-08 – Model Evaluation
**User story:** As a Reliability Engineer, I want to review model performance so that I can understand how accurately failures are detected.

**Acceptance criteria:**
1. Calculate precision and recall.
2. Report false alarm rate.
3. Show median lead time when failure data is available.

## GitHub Projects Board

Create or open the pod project board and add eight items for F-01 to F-08. Each item should contain its user story and acceptance criteria. Use the columns **Backlog, To Do, Doing and Done**. Assign owners and priorities as agreed by the pod.
