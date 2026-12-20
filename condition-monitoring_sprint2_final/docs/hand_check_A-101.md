# Hand check: A-101 and two more assets against the raw readings

Data: `sensor_reading` in `condition_db`. A-101 is class II (vibration limit 7.1 mm/s) and criticality A.
Rule: 3 readings in a row above the limit, 10 minutes apart.

## A-101 vibration (sensor S-A101-VIB), 12 June 2026

| Time | Value | Above 7.1? | Run length |
|---|---|---|---|
| 07:40 | 2.469 | no | 0 |
| 07:50 | 3.078 | no | 0 |
| 08:00 | 7.400 | yes | 1 |
| 08:10 | 7.600 | yes | 2 |
| 08:20 | 7.800 | yes | **3 -> alert** |
| 08:30 | 7.500 | yes | (alert already open) |
| 08:40 | 3.101 | no | |

Expected by hand: one **threshold** alert, `first_reading_time` = 2026-06-12 08:00, `raised_at` = 2026-06-12 08:20.
System output (`GET /api/alerts`): A-101, vibration_rms, threshold, 2026-06-12T08:00:00, 2026-06-12T08:20:00, open. **Match.**

Confirming it gives priority **P1** (criticality A) due 24 hours after creation.

## A-102 vibration (sensor S-A102-VIB), 27 June 2026, trend rule

Last 6 valid readings ending 14:20: 2.641, 3.239, 2.315, 4.600, 4.700, 4.500 (starting 13:30).
- hour mean = 21.995 / 6 = **3.666**
- mean of the 144 readings before them (previous 24 hours) = **2.766**; 1.3 x 2.766 = **3.596**
- 3.666 > 3.596, so a **trend** alert is raised at 14:20 (`first_reading_time` 13:30).
- One step earlier (14:10) the hour mean was 3.315, below 3.596, so no alert yet.

The readings are all below the class II limit of 7.1, so only the trend rule can catch this. System output: A-102, vibration_rms, trend, 2026-06-27T13:30:00, 2026-06-27T14:20:00. **Match.**

## A-201 vibration, 28 June 2026, trend rule (not listed in the TDD)

Last 6 readings ending 22:20: 1.900, 1.965, 1.851, 1.872, 1.999, 1.900, hour mean **1.915**; previous 24 hours mean **1.458**; 1.3 x 1.458 = 1.895.
1.915 > 1.895, so a trend alert follows from the rule. The vibration of this asset really sits about 30 % above the day before.

## Invalid readings

| Reading | Rule | Result |
|---|---|---|
| S-A203-VIB, 18 June 12:00, value -1 | below 0 | excluded, counted |
| S-A201-TMP, 22 June 06:00, value NULL | missing | excluded, counted |

`invalid_readings` for the full run = **2**. Both readings are absent from `GET /api/assets/{id}/readings`.

## Silent sensor

S-A202-TMP: last reading 2026-06-30 09:20. As-of time 10:00 -> 40 minutes, more than 30, so **silent**; asset A-202 is **silent**.
All other sensors have a reading at 09:50 (10 minutes), so they are ok.

## Detection summary (hand count)

| Failure | Time | Alert within the 14 days before? | Detected |
|---|---|---|---|
| A-202 imbalance | 8 June 09:00 | none | no |
| A-101 bearing | 14 June 10:00 | threshold alert, 12 June 08:20 | **yes** |
| A-201 motor winding | 20 June 16:00 | its alert is on 28 June, after the failure | no |
| A-103 lubrication | 25 June 03:00 | none | no |
| A-102 misalignment | 29 June 11:00 | trend alert, 27 June 14:20 | **yes** |

Detected **2 of 5**. Alerts per asset per week = 3 alerts / (6 assets x 30 days / 7) = 3 / 25.71 = **0.12**.
System output: `{"failures": 5, "detected": 2, "alerts_per_asset_per_week": 0.12}`. **Match.**
