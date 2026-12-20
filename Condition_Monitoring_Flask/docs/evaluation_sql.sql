-- Run after loading sql/dataset.sql and applying Flask migrations.
USE condition_db_sprint12;

-- DDL: inspect the seven mapped tables
SHOW TABLES;
DESCRIBE asset;
DESCRIBE alert;
DESCRIBE work_order;

-- JOIN: readings for one asset and indicator
SELECT a.asset_id, a.name, s.sensor_id, s.indicator, r.reading_time, r.value
FROM asset a
JOIN sensor s ON s.asset_id = a.asset_id
JOIN sensor_reading r ON r.sensor_id = s.sensor_id
WHERE a.asset_id = 'A-101' AND s.indicator = 'vibration_rms'
  AND r.reading_time BETWEEN '2026-06-12 07:30:00' AND '2026-06-12 09:00:00'
ORDER BY r.reading_time;

-- Aggregate and GROUP BY: average reading per asset and indicator
SELECT a.asset_id, s.indicator, COUNT(r.reading_id) AS reading_count,
       AVG(r.value) AS average_value, MAX(r.value) AS maximum_value
FROM asset a JOIN sensor s ON s.asset_id=a.asset_id
JOIN sensor_reading r ON r.sensor_id=s.sensor_id
GROUP BY a.asset_id, s.indicator;

-- HAVING: only asset/indicator groups with average vibration over 4.0
SELECT s.asset_id, s.indicator, AVG(r.value) AS avg_value
FROM sensor s JOIN sensor_reading r ON r.sensor_id=s.sensor_id
WHERE s.indicator='vibration_rms'
GROUP BY s.asset_id, s.indicator
HAVING AVG(r.value) > 4.0;

-- IN subquery: assets that have at least one recorded failure
SELECT asset_id, name FROM asset
WHERE asset_id IN (SELECT asset_id FROM failure_record);

-- Scalar subquery: readings above the overall average for vibration
SELECT s.asset_id, r.reading_time, r.value
FROM sensor_reading r JOIN sensor s ON s.sensor_id=r.sensor_id
WHERE s.indicator='vibration_rms'
  AND r.value > (SELECT AVG(r2.value)
                 FROM sensor_reading r2 JOIN sensor s2 ON s2.sensor_id=r2.sensor_id
                 WHERE s2.indicator='vibration_rms');

-- Correlated subquery: latest reading for each sensor
SELECT s.sensor_id, s.asset_id, s.indicator,
       (SELECT MAX(r.reading_time) FROM sensor_reading r WHERE r.sensor_id=s.sensor_id) AS latest_time
FROM sensor s;

-- CTE: count invalid readings by sensor
WITH invalid_counts AS (
  SELECT s.sensor_id, s.indicator,
         SUM(CASE WHEN r.value IS NULL
                   OR (s.indicator='vibration_rms' AND (r.value<0 OR r.value>100))
                   OR (s.indicator='temperature' AND (r.value< -20 OR r.value>150))
                   OR (s.indicator='current' AND (r.value<0 OR r.value>500))
                  THEN 1 ELSE 0 END) AS invalid_count
  FROM sensor s JOIN sensor_reading r ON r.sensor_id=s.sensor_id
  GROUP BY s.sensor_id, s.indicator
)
SELECT * FROM invalid_counts WHERE invalid_count > 0;

-- DML: transaction example on a dedicated practice row (rollback leaves no data change)
START TRANSACTION;
INSERT INTO asset(asset_id,name,asset_class,criticality,zone)
VALUES('A-TMP-01','SQL practice asset','II','C','Training');
SAVEPOINT before_update;
UPDATE asset SET name='Updated SQL practice asset' WHERE asset_id='A-TMP-01';
ROLLBACK TO SAVEPOINT before_update;
ROLLBACK;

-- Real work-order/alert data should be changed through the application so status rules are enforced.
