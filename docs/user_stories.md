# User Stories: Condition Monitoring (MFG-CP-05)

Roles: **Reliability Engineer**, **Maintenance Planner**, **Plant Manager**

---

## F-01: Sensor data ingestion
**As a** reliability engineer, **I want** vibration, temperature and current readings collected continuously from each critical asset, **so that** I always have up-to-date condition data to analyse.

**Acceptance criteria**
- [ ] Vibration RMS (mm/s), bearing temperature (deg C) and motor current (A) are ingested at 1 Hz or better
- [ ] Readings are stored as time series per asset
- [ ] Vibration below 0 or above 100 mm/s is stored as invalid
- [ ] Temperature below -20 or above 150 deg C is stored as invalid
- [ ] Invalid readings are excluded from features and alerts

---

## F-02: Feature windows
**As a** reliability engineer, **I want** summary values calculated from the raw readings every 10 minutes, **so that** I can see condition trends instead of noisy raw data.

**Acceptance criteria**
- [ ] Every 10 minutes per asset, features are computed from 1-hour sliding windows
- [ ] Features are: vibration_rms (mean), vibration_peak, vibration_kurtosis, temperature_mean, temperature_slope (deg C per hour), current_mean
- [ ] Each set of features is stored with the window end time

---

## F-03: Threshold alerts
**As a** reliability engineer, **I want** an alert when vibration or temperature stays above its limit, **so that** I am warned about clear deterioration early.

**Acceptance criteria**
- [ ] Vibration alert when vibration_rms exceeds 7.1 mm/s (Class II) or 4.5 mm/s (Class I) for 3 consecutive 10-minute windows
- [ ] Temperature alert when temperature_mean exceeds 85 deg C for 3 consecutive windows
- [ ] A single window above the limit does not raise an alert

---

## F-04: Anomaly model
> **Scope note (Sprint 1):** training the isolation forest per asset (first criterion below) is
> **deferred / excluded for now**. The anomaly *alert rule* (score >= 0.70, 3 consecutive windows)
> is still in scope and works on an `anomaly_score` supplied to each window feature.
**As a** reliability engineer, **I want** a model that learns each asset's normal behaviour and flags unusual windows, **so that** problems are found before simple thresholds are crossed.

**Acceptance criteria**
- [ ] An isolation forest is trained per asset on at least 14 days of healthy data
- [ ] Each window is scored; a window with score >= 0.70 is anomalous
- [ ] An anomaly alert is raised when 3 consecutive windows are anomalous

---

## F-05: False alarm budget
**As a** maintenance planner, **I want** the number of false alarms limited per asset, **so that** technicians are not sent out for nothing and keep trusting the alerts.

**Acceptance criteria**
- [ ] Each asset may have at most 2 alerts per week that end as false_alarm
- [ ] Above that limit, the model threshold is raised by 0.05 for the next 7 days
- [ ] A review task is created when the limit is exceeded

---

## F-06: Sensor health
**As a** reliability engineer, **I want** to be told when a sensor stops sending data or gets stuck, **so that** a silent sensor is never mistaken for a healthy machine.

**Acceptance criteria**
- [ ] If no reading arrives for 30 minutes, a sensor_silent alert is raised
- [ ] If a sensor value is constant for 60 minutes, a sensor_stuck alert is raised
- [ ] Missing data is not treated as normal

---

## F-07: Work order
**As a** maintenance planner, **I want** a work order created automatically from a confirmed alert, **so that** maintenance is scheduled before the machine fails.

**Acceptance criteria**
- [ ] A confirmed alert creates a corrective maintenance work order
- [ ] Due time by asset criticality: A within 24 hours, B within 72 hours, C within 7 days
- [ ] The work order includes the asset, the alert indicator, the trend chart reference and the recommended check

---

## F-08: Model evaluation
**As a** plant manager, **I want** to see how well the detector predicts failures, **so that** I can trust it and confirm it reduces unplanned downtime.

**Acceptance criteria**
- [ ] Precision and recall are reported on labelled failures in the test period
- [ ] Lead time (first confirmed alert to failure) is reported as the median per asset class
- [ ] A new model is promoted only if its recall is higher than the current model at the same false alarm rate
- [ ] The detector is compared against the threshold baseline
