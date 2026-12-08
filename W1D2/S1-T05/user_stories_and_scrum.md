# Agile & Scrum – Guided Hands-on

**Day Code:** W1D2  
**Epic / Module:** W1D2 – Agile & Scrum Essentials – Guided Hands-on Task  
**Task ID:** S1-T05  
**Project:** MFG-CP-05 – Predictive Maintenance & Condition Monitoring

## 1. Scrum Roles and Events

- **Product Owner:** Maintains and prioritizes the product backlog.
- **Scrum Master:** Supports the team and helps remove blockers.
- **Developers:** Build and test the product.
- **Sprint Planning:** Select work and set the sprint goal.
- **Daily Scrum:** Share progress and plan the day.
- **Sprint Review:** Demonstrate completed work.
- **Sprint Retrospective:** Discuss improvements for the next sprint.

## 2. Five User Stories for MFG-CP-05

### US-01 – Collect sensor readings
**User story:** As a Reliability Engineer, I want to collect vibration, temperature and current readings so that machine condition can be monitored.

**Acceptance criteria:**
1. Record sensor ID, asset ID, timestamp and reading value.
2. Accept vibration, temperature and current readings.
3. Mark readings outside valid limits as invalid.

### US-02 – Calculate feature windows
**User story:** As a Reliability Engineer, I want to calculate features from recent readings so that I can understand machine behaviour.

**Acceptance criteria:**
1. Use valid readings from a one-hour window.
2. Update the window every ten minutes.
3. Calculate the required vibration, temperature and current features.

### US-03 – Generate threshold alerts
**User story:** As a Reliability Engineer, I want alerts when readings exceed configured limits so that abnormal conditions can be investigated.

**Acceptance criteria:**
1. Apply the correct vibration limit based on asset class.
2. Apply the 85°C temperature limit.
3. Generate an alert after three consecutive windows exceed a limit.

### US-04 – Detect abnormal behaviour
**User story:** As a Reliability Engineer, I want an anomaly model to identify unusual feature patterns so that issues beyond fixed thresholds can be detected.

**Acceptance criteria:**
1. Score each feature window using the anomaly model.
2. Treat a score of 0.70 or above as anomalous.
3. Generate an alert after three consecutive anomalous windows.

### US-05 – Track false alarms
**User story:** As a Reliability Engineer, I want to record false alarms so that repeated unnecessary alerts can be controlled.

**Acceptance criteria:**
1. Allow the user to mark an alert as a false alarm.
2. Track the weekly false-alarm count for each asset.
3. Apply the configured false-alarm budget and flag when it is exceeded.

## 3. GitHub Projects Board

Create a project board named **MFG-CP-05 – Sprint Backlog**. Add these status columns:

1. Backlog
2. To Do
3. Doing
4. Done

Add US-01 to US-05 as separate items. Include the user story and acceptance criteria in each item, then move the items as work progresses.

## 4. Mock Daily Scrum

- **Yesterday:** Reviewed Scrum roles and drafted the project user stories.
- **Today:** Add the stories to GitHub Projects and review their acceptance criteria.
- **Blockers:** No blockers currently.

## 5. Short Retrospective

- **Went well:** The user stories are connected to the project features.
- **Improve:** Keep acceptance criteria clear and testable.
- **Action:** Update the board regularly and discuss blockers early.


