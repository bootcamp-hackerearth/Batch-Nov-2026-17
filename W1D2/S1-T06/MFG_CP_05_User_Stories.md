US-01: F-01 – Sensor Data Ingestion
User Story

As a reliability engineer, I want the system to collect vibration, bearing temperature, and motor current readings from each critical asset so that I can continuously monitor machine conditions.

Acceptance Criteria
1. The system must ingest vibration RMS (mm/s), bearing temperature (°C), and motor current (A).
2. Sensor readings must be collected at 1 Hz or better for each critical asset.
3. Each reading must store the asset/sensor reference, indicator, value, and timestamp.
4. Vibration readings below 0 or above 100 mm/s must be marked invalid.
5. Temperature readings below -20°C or above 150°C must be marked invalid.
6. Invalid readings must be stored as invalid and excluded from further processing.
US-02: F-02 – Feature Windows
User Story

As a reliability engineer, I want the system to calculate machine condition features using historical sensor readings so that I can identify changes in equipment behaviour.

Acceptance Criteria
1. The system must calculate features every 10 minutes for each asset.
2. Each calculation must use a 1-hour sliding window of valid readings.
3. The system must calculate:
   - Vibration RMS mean.
   - Vibration peak.
   - Vibration kurtosis.
   - Temperature mean.
   - Temperature slope (°C per hour).
   - Current mean.
4. Each calculated feature must be stored with its corresponding window end time.
5. Invalid sensor readings must not be included in feature calculations.
US-03: F-03 – Threshold Alerts
User Story

As a reliability engineer, I want the system to generate alerts when vibration or temperature exceeds defined limits so that maintenance teams can identify potential equipment problems early.

Acceptance Criteria
1. For Class II machines, the vibration RMS limit must be 7.1 mm/s.
2. For Class I machines, the vibration RMS limit must be 4.5 mm/s.
3. A vibration alert must be generated when the applicable limit is exceeded for three consecutive 10-minute windows.
4. A temperature alert must be generated when the temperature mean exceeds 85°C for three consecutive windows.
5. No threshold alert should be generated when the condition does not exceed the limit for three consecutive windows.
US-04: F-04 – Anomaly Model
User Story

As a reliability engineer, I want the system to identify abnormal machine behaviour using an anomaly detection model so that I can detect possible failures that fixed thresholds may not identify.

Acceptance Criteria
1. The system must train an Isolation Forest model separately for each asset.
2. Training must use at least 14 days of healthy data.
3. Healthy training data must have no failure within 14 days after the training period.
4. The system must calculate an anomaly score for each feature window.
5. A window must be classified as anomalous when its score is greater than or equal to 0.70.
6. An anomaly alert must be generated when three consecutive windows are anomalous.
US-05: F-05 – False Alarm Budget
User Story

As a reliability engineer, I want the system to control false alarms for each asset so that maintenance teams are not overloaded with unnecessary alerts.

Acceptance Criteria
1. Each asset must have a maximum false alarm budget of two alerts per week.
2. The system must track alerts that are classified as false_alarm.
3. When an asset exceeds two false alarms in a week, its model threshold must increase by 0.05.
4. The increased threshold must remain active for the next seven days.
5. The system must create a review task when the false alarm budget is exceeded.
US-06: F-06 – Sensor Health
User Story

As a maintenance engineer, I want the system to monitor sensor health so that I can identify sensors that have stopped reporting or are providing constant readings.

Acceptance Criteria
1. The system must monitor incoming sensor readings.
2. If no reading is received for 30 minutes, the system must generate a sensor_silent alert.
3. If a sensor provides the same constant value for 60 minutes, the system must generate a sensor_stuck alert.
4. Sensor health alerts must identify the affected sensor and asset.
5. Missing or stuck sensor data must not be treated as evidence that the machine is healthy.
US-07: F-07 – Maintenance Work Order
User Story

As a maintenance planner, I want confirmed condition alerts to automatically create corrective maintenance work orders so that maintenance activities can be planned and completed before equipment failure.

Acceptance Criteria
1. A confirmed alert must create a corrective maintenance work order.
2. Work order priority must depend on asset criticality:
   - Criticality A: Due within 24 hours.
   - Criticality B: Due within 72 hours.
   - Criticality C: Due within 7 days.
3. Each work order must include the asset reference.
4. Each work order must include the alert indicator.
5. Each work order must include a trend chart reference.
6. Each work order must include the recommended check.
7. The system must link the created work order to the confirmed alert.
US-08: F-08 – Model Evaluation
User Story

As a reliability engineer, I want to evaluate anomaly detection model performance using labelled failure data so that I can determine whether a new model performs better than the current model.

Acceptance Criteria
1. The system must calculate precision using labelled test data.
2. The system must calculate recall using labelled test data.
3. The system must calculate lead time between the first confirmed alert and the actual failure event.
4. Median lead time must be calculated separately for each asset class.
5. The system must evaluate recall at the agreed false alarm budget.
6. A new model must only be promoted when its recall is higher than the current model at the same false alarm rate.