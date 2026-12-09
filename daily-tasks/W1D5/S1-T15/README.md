# W1D5 – S1-T15: Functions, Scope & Comprehensions

## Task
Model table 'reading' as a Python class (Time series (hypertable)); fields: sensor_id, ts, value, valid, PRIMARY KEY (sensor_id, ts) | Model table 'window_feature' as a Python class (Features per 10 minute window); fields: asset_id, window_end, vibration_rms, vibration_peak, vibration_kurtosis, temperature_mean, temperature_slope, current_mean, anomaly_score

## User story
As a trainee developer, I want to implement the project work for Functions, Scope & Comprehensions inside MFG-CP-05 (Predictive maintenance & condition monitoring) so that the day’s learning becomes part of a realistic end-to-end manufacturing maintenance & asset management application.

## Work done
- Implemented the project change assigned to this backlog item.
- Kept the change aligned with the MFG-CP-05 module and its existing structure.
- The integrated application and test suite are kept in the project folder created under `W1D1/S1-T03`.

## Implementation task
Model table 'reading' as a Python class (Time series (hypertable)); fields: sensor_id, ts, value, valid, PRIMARY KEY (sensor_id, ts) | Model table 'window_feature' as a Python class (Features per 10 minute window); fields: asset_id, window_end, vibration_rms, vibration_peak, vibration_kurtosis, temperature_mean, temperature_slope, current_mean, anomaly_score

## Acceptance / evidence
MFG-CP-05 runs successfully and tests pass after the change; only the planned scope is implemented; branch is pushed; the new flow is testable; the trainee can explain how today’s project work supports the overall reliability engineer, maintenance planner, or plant management journey. Milestone: Week 1 checkpoint: quiz.

## Learning outcome
Learn how the same concept is applied in a real project, how one day’s work connects to earlier and later tasks, and how to deliver in a professional sprint-based manner.

## Implementation reference
Extend the MFG-CP-05 project based on the Project Task column of this workbook. Keep the implementation aligned to the correct layer (core Python module or CLI) and test the integration point after coding.
