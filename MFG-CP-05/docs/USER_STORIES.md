# MFG-CP-05 Sprint 1 User Stories (F-01 to F-07)

| ID | User story | Acceptance criteria |
|---|---|---|
| US-01 / F-01 | As a maintenance planner, I want to read stored sensor readings by asset, indicator and time window so I can inspect condition history. | Valid readings are displayed; NULL/out-of-range readings are excluded and counted. |
| US-02 / F-02 | As a reliability engineer, I want threshold alerts after three consecutive 10-minute readings exceed the approved limit. | Three consecutive qualifying readings create one alert; non-consecutive readings do not. |
| US-03 / F-03 | As a reliability engineer, I want a simple trend rule to identify a rising condition. | A rolling 6-reading mean is compared with the immediately preceding 144 valid readings; alert when ratio exceeds 1.3. |
| US-04 / F-04 | As a planner, I want to confirm or reject alerts so only valid issues proceed. | Confirmation changes status; false alarm requires a non-empty reason. |
| US-05 / F-05 | As a technician, I want one work order for each confirmed alert with a due time based on criticality. | A→P1=24h, B→P2=72h, C→P3=168h; repeated confirmation cannot create another order. |
| US-06 / F-06 | As a planner, I want silent sensors and asset health states visible. | Sensor is silent when latest reading is older than 30 minutes; asset is silent/watch/ok. |
| US-07 / F-07 | As plant management, I want a count-based detection summary. | A failure is counted as detected when same-asset alert exists in the preceding 14 days; weekly alert counts are shown. |
