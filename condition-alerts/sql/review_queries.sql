-- 1. Compare counts against dataset.sql: 6, 18, 3, 5, 76245.
SELECT 'asset' AS table_name, COUNT(*) AS row_count FROM asset
UNION ALL SELECT 'sensor',COUNT(*) FROM sensor
UNION ALL SELECT 'threshold',COUNT(*) FROM threshold
UNION ALL SELECT 'failure_record',COUNT(*) FROM failure_record
UNION ALL SELECT 'sensor_reading',COUNT(*) FROM sensor_reading;

-- 2. INNER JOIN and range filter: planted threshold, 7.4, 7.6, 7.8, 7.5.
SELECT s.asset_id,s.indicator,r.reading_time,r.value,t.limit_value
FROM sensor_reading r JOIN sensor s ON s.sensor_id=r.sensor_id
JOIN asset a ON a.asset_id=s.asset_id
JOIN threshold t ON t.indicator=s.indicator AND t.asset_class=a.asset_class
WHERE s.asset_id='A-101' AND s.indicator='vibration_rms'
AND r.reading_time BETWEEN '2026-06-12 08:00:00' AND '2026-06-12 08:30:00'
ORDER BY r.reading_time;

-- 3. Independent trend hand-check: last 6 vs previous 144 valid values as of 14:20.
WITH recent150 AS (
 SELECT reading_time,value FROM sensor_reading
 WHERE sensor_id='S-A102-VIB' AND reading_time<='2026-06-27 14:20:00'
 AND value BETWEEN 0 AND 100 ORDER BY reading_time DESC LIMIT 150
), numbered AS (
 SELECT reading_time,value,ROW_NUMBER() OVER (ORDER BY reading_time DESC) AS rn FROM recent150
), means AS (
 SELECT AVG(CASE WHEN rn<=6 THEN value END) AS hour_mean,
 AVG(CASE WHEN rn>6 THEN value END) AS day_mean FROM numbered
)
SELECT hour_mean,day_mean,1.3*day_mean AS comparison_limit,
       hour_mean>1.3*day_mean AS trend_triggered FROM means;

-- 4. Count invalid per indicator: NULL must be checked explicitly.
SELECT s.indicator,COUNT(*) AS invalid_count
FROM sensor_reading r JOIN sensor s ON s.sensor_id=r.sensor_id
WHERE r.value IS NULL
OR (s.indicator='vibration_rms' AND r.value NOT BETWEEN 0 AND 100)
OR (s.indicator='temperature' AND r.value NOT BETWEEN -20 AND 150)
OR (s.indicator='current' AND r.value NOT BETWEEN 0 AND 500)
GROUP BY s.indicator;

-- 5. Correlated EXISTS: expected A-101 and A-102 detected after a fresh full run.
SELECT f.failure_id,f.asset_id,f.failed_at,
EXISTS(SELECT 1 FROM alert a WHERE a.asset_id=f.asset_id
AND a.raised_at>=DATE_SUB(f.failed_at,INTERVAL 14 DAY)
AND a.raised_at<f.failed_at) AS detected
FROM failure_record f ORDER BY f.failure_id;

-- 6. Aggregate rate and duplicate checks.
SELECT COUNT(*) AS total_alerts FROM alert;
SELECT asset_id,indicator,COUNT(*) FROM alert WHERE status='open'
GROUP BY asset_id,indicator HAVING COUNT(*)>1;
SELECT alert_id,COUNT(*) FROM work_order GROUP BY alert_id HAVING COUNT(*)>1;
WITH data_period AS (
 SELECT CAST(TIMESTAMPDIFF(SECOND, MIN(reading_time), MAX(reading_time)) + 600 AS DOUBLE) / 604800 AS weeks
 FROM sensor_reading
)
SELECT ROUND(COALESCE((SELECT COUNT(*) FROM alert) /
 NULLIF((SELECT COUNT(*) FROM asset)*weeks,0),0),6) AS alerts_per_asset_per_week FROM data_period;

-- 7. LEFT JOIN and CTE, sensor silence at configured as-of (official default).
WITH latest AS (
 SELECT sensor_id,MAX(reading_time) AS last_time FROM sensor_reading
 WHERE reading_time<='2026-06-30 10:00:00' GROUP BY sensor_id
)
SELECT s.sensor_id,l.last_time FROM sensor s LEFT JOIN latest l ON s.sensor_id=l.sensor_id
WHERE l.last_time IS NULL OR l.last_time<'2026-06-30 09:30:00';

-- 8. Work order FK/priority/due time evidence.
SELECT a.alert_id,a.asset_id,a.status,w.work_order_id,w.priority,w.created_at,w.due_by,
 TIMESTAMPDIFF(HOUR,w.created_at,w.due_by) AS due_hours
FROM alert a JOIN work_order w ON a.work_order_id=w.work_order_id;

-- 9. Transaction and SAVEPOINT demonstration: no persistent changes.
START TRANSACTION;
SET @demo_alert_id = (SELECT MIN(alert_id) FROM alert WHERE status='open');
SAVEPOINT before_demo;
UPDATE alert SET false_alarm_reason='Temporary rollback demonstration'
WHERE alert_id=@demo_alert_id AND status='open';
SELECT alert_id,false_alarm_reason FROM alert WHERE alert_id=@demo_alert_id;
ROLLBACK TO SAVEPOINT before_demo;
SELECT alert_id,false_alarm_reason FROM alert WHERE alert_id=@demo_alert_id;
ROLLBACK;


-- 10. Inspect execution plans in MySQL Workbench (read-only).
EXPLAIN
SELECT reading_time, value
FROM sensor_reading
WHERE sensor_id = 'S-A101-VIB'
  AND reading_time BETWEEN '2026-06-12 08:00:00' AND '2026-06-12 08:30:00'
ORDER BY reading_time;

EXPLAIN
SELECT f.failure_id,
       EXISTS (
           SELECT 1 FROM alert a
           WHERE a.asset_id = f.asset_id
             AND a.raised_at >= DATE_SUB(f.failed_at, INTERVAL 14 DAY)
             AND a.raised_at < f.failed_at
       ) AS detected
FROM failure_record f;
