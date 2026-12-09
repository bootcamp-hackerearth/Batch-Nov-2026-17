# MFG-CP-05 feature user stories

- **F-01 Sensor ingestion:** As a reliability engineer, I want sensor readings stored with asset, sensor, indicator, value and timestamp. Acceptance: supported indicators and physical ranges validated; invalid readings retained as invalid and excluded from analytics.
- **F-02 Feature windows:** I want valid readings summarized in one-hour windows every ten minutes. Acceptance: vibration mean, peak, kurtosis; temperature mean and slope; current mean are stored.
- **F-03 Threshold alerts:** I want persistent threshold breaches flagged. Acceptance: Class II >7.1 mm/s; Class I >4.5 mm/s; temperature mean >85 °C; three consecutive windows.
- **F-04 Anomaly model:** I want unusual multi-sensor patterns detected per asset. Acceptance: Isolation Forest uses at least 14 days healthy data; three consecutive scores >=0.70 trigger an alert.
- **F-05 False-alarm budget:** I want false alarms counted per asset per week. Acceptance: maximum two; above this raise threshold by 0.05 for seven days and require review.
- **F-06 Sensor health:** I want missing/frozen telemetry detected. Acceptance: silent after 30 minutes; stuck after 60 minutes of identical readings.
- **F-07 Work order:** I want confirmed alerts converted to corrective work orders. Acceptance: A due in 24h, B in 72h, C in 7 days.
- **F-08 Model evaluation:** I want model performance compared with labelled failures. Acceptance: precision, recall, median lead time and recall-at-budget reported; promotion only when recall improves at the same false-alarm rate.
