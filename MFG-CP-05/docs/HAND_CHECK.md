# Dataset hand-check guide (Technical Design, section 20)

Use the supplied June 2026 MySQL dataset. These planted records are the reviewer-friendly checks called out in the revised Technical Design:

| Asset / sensor | Planted event | Expected rule result |
|---|---|---|
| A-101 / S-A101-VIB | Vibration rises to about 7.4–7.8 from 12 June 08:00 | One `threshold` alert; `first_reading_time` begins at 08:00 after three consecutive 10-minute readings |
| A-102 / S-A102-VIB | Vibration is about 4.6 from 27 June 14:00 to 14:50 | One `trend` alert; six-reading mean exceeds 1.3 × preceding 144-reading mean |
| A-203 / S-A203-VIB | Value -1 on 18 June 12:00 | Excluded as physically invalid and counted |
| A-201 / S-A201-TMP | NULL on 22 June 06:00 | Excluded as invalid and counted |
| A-202 / S-A202-TMP | Latest reading 30 June 09:20 | Silent at configured as-of time 10:00 (40 minutes old) |

## SQL checks for the raw evidence

```sql
USE condition_db;

-- A-101 threshold sequence.
SELECT r.reading_time, r.value
FROM sensor_reading r JOIN sensor s ON s.sensor_id = r.sensor_id
WHERE s.asset_id = 'A-101' AND s.indicator = 'vibration_rms'
  AND r.reading_time BETWEEN '2026-06-12 08:00:00' AND '2026-06-12 08:30:00'
ORDER BY r.reading_time;

-- A-102 trend period; compare six event readings with the 144 immediately before.
SELECT r.reading_time, r.value
FROM sensor_reading r JOIN sensor s ON s.sensor_id = r.sensor_id
WHERE s.asset_id = 'A-102' AND s.indicator = 'vibration_rms'
  AND r.reading_time BETWEEN '2026-06-26 14:00:00' AND '2026-06-27 14:50:00'
ORDER BY r.reading_time;

-- Planted invalid readings.
SELECT s.asset_id, s.sensor_id, s.indicator, r.reading_time, r.value
FROM sensor_reading r JOIN sensor s ON s.sensor_id = r.sensor_id
WHERE (s.sensor_id = 'S-A203-VIB' AND r.reading_time = '2026-06-18 12:00:00')
   OR (s.sensor_id = 'S-A201-TMP' AND r.reading_time = '2026-06-22 06:00:00');

-- Silent sensor last record.
SELECT sensor_id, MAX(reading_time) AS latest_reading_time
FROM sensor_reading WHERE sensor_id = 'S-A202-TMP' AND reading_time <= '2026-06-30 10:00:00'
GROUP BY sensor_id;
```

After `POST /api/rules/run`, compare the `alert` table with the rule output:

```sql
SELECT alert_id, asset_id, indicator, alert_type, first_reading_time, raised_at, status
FROM alert ORDER BY raised_at;
```

The trend rule is evaluated as a rolling window across the requested period (with a 24-hour look-back when `from` is supplied). This is necessary to find the A-102 planted event even though later readings in the month return to normal.
