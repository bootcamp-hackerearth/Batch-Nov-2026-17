-- S2-T03: Asset and Sensor tables for MFG-CP-05
-- MySQL 8.0+
-- Run this script in MySQL Workbench.
CREATE DATABASE IF NOT EXISTS condition_monitoring
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE condition_monitoring;

CREATE TABLE IF NOT EXISTS asset (
    asset_id VARCHAR(40) PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    `class` VARCHAR(2) NOT NULL,
    criticality CHAR(1) NOT NULL,
    installed_on DATE NULL,
    CONSTRAINT chk_asset_class CHECK (`class` IN ('I', 'II')),
    CONSTRAINT chk_asset_criticality CHECK (criticality IN ('A', 'B', 'C'))
);

CREATE TABLE IF NOT EXISTS sensor (
    sensor_id VARCHAR(40) PRIMARY KEY,
    asset_id VARCHAR(40) NOT NULL,
    indicator VARCHAR(30) NOT NULL,
    unit VARCHAR(20) NOT NULL,
    CONSTRAINT fk_sensor_asset
        FOREIGN KEY (asset_id) REFERENCES asset(asset_id)
        ON DELETE RESTRICT,
    CONSTRAINT chk_sensor_indicator
        CHECK (indicator IN ('vibration_rms', 'temperature', 'current'))
);

-- Sample rows for verification. These IDs are safe to use in a fresh database.
INSERT INTO asset (asset_id, name, `class`, criticality, installed_on)
VALUES
    ('M-101', 'Main Conveyor Motor', 'II', 'A', '2026-01-10'),
    ('M-102', 'Cooling Pump', 'I', 'B', '2026-02-15')
ON DUPLICATE KEY UPDATE
    name = VALUES(name),
    `class` = VALUES(`class`),
    criticality = VALUES(criticality),
    installed_on = VALUES(installed_on);

INSERT INTO sensor (sensor_id, asset_id, indicator, unit)
VALUES
    ('S-101', 'M-101', 'vibration_rms', 'mm/s'),
    ('S-102', 'M-101', 'temperature', 'Celsius'),
    ('S-103', 'M-102', 'current', 'Ampere')
ON DUPLICATE KEY UPDATE
    asset_id = VALUES(asset_id),
    indicator = VALUES(indicator),
    unit = VALUES(unit);

-- Verification queries
SHOW TABLES;
DESCRIBE asset;
DESCRIBE sensor;
SELECT * FROM asset ORDER BY asset_id;
SELECT * FROM sensor ORDER BY sensor_id;

-- Expected relationship check: each sensor must point to an existing asset.
SELECT s.sensor_id, s.asset_id, a.name AS asset_name, s.indicator, s.unit
FROM sensor AS s
JOIN asset AS a ON a.asset_id = s.asset_id
ORDER BY s.sensor_id;
