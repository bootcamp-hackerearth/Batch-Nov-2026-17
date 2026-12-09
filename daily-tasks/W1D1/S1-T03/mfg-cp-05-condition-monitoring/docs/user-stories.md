# MFG-CP-05 — Sprint 1 User Stories and Acceptance Criteria

These concise stories cover the eight feature IDs named in the Problem Statement.

## F-01 — Sensor data ingestion
As a reliability engineer, I want vibration RMS, bearing temperature and motor
current readings stored with their asset, sensor and timestamp, so that machine
condition can be analysed consistently.

**Acceptance:** required fields are checked; supported indicators and physical
ranges are validated; invalid values are stored as invalid and never used for
features or alerts; duplicate sensor/timestamp pairs are rejected.

## F-02 — Feature windows
As a reliability engineer, I want valid readings summarised in a one-hour sliding
window every ten minutes, so that trends are available for detection.

**Acceptance:** calculate vibration mean, peak and kurtosis, temperature mean
and slope in °C/hour, and current mean; ignore invalid readings.

## F-03 — Threshold alerts
As a reliability engineer, I want persistent threshold breaches to raise alerts,
so that early deterioration is reviewed before failure.

**Acceptance:** Class II vibration > 7.1 mm/s; Class I > 4.5 mm/s; temperature
mean > 85 °C; require three consecutive ten-minute windows.

## F-04 — Anomaly model
As a reliability engineer, I want an Isolation Forest trained per asset using at
least 14 days of healthy data, so that unusual combinations of indicators can
be identified.

**Acceptance:** training windows must not have a labelled failure in the
following 14 days; three consecutive scores at or above the configured
threshold raise an anomaly alert.

## F-05 — False-alarm budget
As a maintenance planner, I want false alarms counted per asset per week, so
that repeated low-value alerts do not overload technicians.

**Acceptance:** allow at most two false alarms per asset per rolling week; above
the budget, raise the threshold by 0.05 for seven days and create a review task.

## F-06 — Sensor health
As a reliability engineer, I want silent and stuck sensors identified, so that
missing or frozen telemetry is not mistaken for healthy equipment.

**Acceptance:** no reading for 30 minutes raises `sensor_silent`; identical
values spanning 60 minutes raise `sensor_stuck`.

## F-07 — Work order
As a maintenance planner, I want a confirmed alert to create a corrective work
order with asset context and a due time, so that maintenance can be scheduled.

**Acceptance:** criticality A due in 24 hours, B in 72 hours and C in 7 days;
only a new alert can be confirmed once.

## F-08 — Model evaluation
As plant management, I want precision, recall and median lead time measured
against labelled failures, so that model performance can be reviewed.

**Acceptance:** an alert is considered a true alert when it occurs within the
14 days before a labelled failure; report precision, recall, false alarms and
median lead time; promote a candidate only when recall at the same false-alarm
rate is higher than the current model.
