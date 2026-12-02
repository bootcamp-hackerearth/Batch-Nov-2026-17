# MFG-CP-05 - Sprint 1 User Stories

## US-01: Sensor Data Ingestion

As a reliability engineer, I want to collect sensor readings from critical assets so that I can continuously monitor equipment condition.

### Acceptance Criteria

- Collect vibration RMS in mm/s, bearing temperature in degrees Celsius and motor current in amperes.
- Support a sampling rate of 1 Hz or better.
- Store sensor readings as time-series data.
- Mark vibration readings below 0 or above 100 mm/s as invalid.
- Mark temperature readings below -20 or above 150 degrees Celsius as invalid.
- Store invalid readings but exclude them from feature calculations and alerts.
- A vibration reading of -1 must be stored as invalid and excluded from features.

## US-02: Feature Window Calculation

As a reliability engineer, I want sensor readings to be converted into meaningful condition features so that I can identify equipment deterioration.

### Acceptance Criteria

- Calculate features separately for each asset every 10 minutes using a one-hour sliding window.
- Calculate the following six features:
  - vibration_rms: mean vibration RMS
  - vibration_peak
  - vibration_kurtosis
  - temperature_mean
  - temperature_slope
  - current_mean
- Calculate kurtosis using the fourth standardised moment.
- Calculate temperature slope using least squares in degrees Celsius per hour.
- Store calculated features with the window end time.
- A pure sine wave must have kurtosis approximately 1.5, while the specified sine wave with impulses must have kurtosis above 3.

## US-03: Threshold-Based Alerts

As a reliability engineer, I want alerts when equipment condition exceeds defined limits so that I can investigate potential failures.

### Acceptance Criteria

- Use a vibration threshold of 4.5 mm/s for Class I machines.
- Use a vibration threshold of 7.1 mm/s for Class II machines.
- Generate a vibration alert when vibration_rms exceeds the applicable threshold for three consecutive 10-minute windows.
- Generate a temperature alert when temperature_mean exceeds 85 degrees Celsius for three consecutive windows.
- Two consecutive threshold violations followed by a normal window must not generate an alert.
- A Class II asset with vibration_rms of 7.2 mm/s for three consecutive windows must generate a threshold alert.

## US-04: Anomaly Detection

As a reliability engineer, I want to detect abnormal equipment behaviour using a machine learning model so that potential failures can be identified before breakdown.

### Acceptance Criteria

- Train an Isolation Forest model separately for each asset.
- Use at least 14 days of healthy training data.
- The healthy training period must have no failure within 14 days after that period.
- Calculate an anomaly score for each feature window.
- Classify a window as anomalous when its score is greater than or equal to 0.70 under the default threshold.
- Generate an anomaly alert after three consecutive anomalous windows.
- Do not create a duplicate anomaly alert when an open anomaly alert already exists for the asset.
- Apply the adjusted model threshold when required by F-05.

## US-05: False Alarm Budget

As a reliability engineer, I want to control excessive false alarms so that maintenance teams can focus on meaningful alerts.

### Acceptance Criteria

- Track alerts ending in false_alarm separately for each asset.
- Allow at most two false alarms per asset per week.
- When the weekly false alarm count exceeds two, increase the model threshold by 0.05 for the next seven days.
- Create a review task when the budget is exceeded.
- Three false alarms for one asset within one week must trigger the threshold adjustment and review task.

## US-06: Sensor Health Monitoring

As a reliability engineer, I want to identify malfunctioning sensors so that missing or unreliable sensor data does not create monitoring blind spots.

### Acceptance Criteria

- Generate a sensor_silent alert when no reading arrives for 30 minutes.
- Generate a sensor_stuck alert when a sensor reports identical values for 60 minutes.
- Monitor sensor health individually for each sensor.
- A sensor with no readings for 30 minutes must generate a sensor_silent alert.

## US-07: Maintenance Work Order Generation

As a maintenance planner, I want confirmed condition alerts to generate corrective maintenance work orders so that maintenance can be scheduled before equipment failure.

### Acceptance Criteria

- Create a corrective maintenance work order for a confirmed alert.
- Set the work order due time according to asset criticality:
  - Criticality A: within 24 hours.
  - Criticality B: within 72 hours.
  - Criticality C: within seven days.
- Include the asset, alert indicator, trend chart reference and recommended check in the work order.
- An alert confirmed at 10:00 for a criticality A asset must produce a work order due by 10:00 the following day.

## US-08: Model Performance Evaluation

As a plant manager, I want to evaluate predictive maintenance model performance so that I can determine whether the model provides reliable early failure warnings.

### Acceptance Criteria

- Evaluate model performance using labelled failures in the test period.
- Calculate precision and recall.
- Treat an alert with no failure within the following 14 days as a false alarm for model evaluation.
- Calculate lead time from the first confirmed alert to the failure event.
- Calculate median lead time per asset class.
- Evaluate recall within the false alarm budget of two false alarms per asset per week.
- Promote a new model only when its recall is higher than the current model at the same false alarm rate.
- Calculated precision and recall must match manually calculated results for the specified labelled test data.


## Open Requirement Clarifications

- CL-01: The relationship between the 24-hour vibration trend in BRD AC-01 and the three consecutive windows in F-03 and R-01.
- CL-02: Whether work order creation occurs immediately after alert generation or only after alert confirmation, and how confirmation relates to work order creation.
- CL-03: The expected model review workflow for missed failures under BRD AC-02.