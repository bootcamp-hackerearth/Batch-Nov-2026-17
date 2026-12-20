-- MFG-CP-05 sample dataset for the Condition Alert capstone (practice project, not production)
-- Load with: mysql -u root -p < MFG-CP-05_condition_dataset.sql
-- Creates database condition_db with the provided tables. Trainees create the alert and work_order tables.
-- Expected counts after loading: asset 6, sensor 18, threshold 3, failure_record 5, sensor_reading 76245

DROP DATABASE IF EXISTS condition_db;
CREATE DATABASE condition_db CHARACTER SET utf8mb4;
USE condition_db;

CREATE TABLE asset (
  asset_id VARCHAR(20) PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  asset_class VARCHAR(10) NOT NULL,
  criticality CHAR(1) NOT NULL,
  zone VARCHAR(20)
) ENGINE=InnoDB;

CREATE TABLE sensor (
  sensor_id VARCHAR(20) PRIMARY KEY,
  asset_id VARCHAR(20) NOT NULL,
  indicator VARCHAR(20) NOT NULL,
  unit VARCHAR(10) NOT NULL,
  FOREIGN KEY (asset_id) REFERENCES asset(asset_id)
) ENGINE=InnoDB;

CREATE TABLE sensor_reading (
  reading_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  sensor_id VARCHAR(20) NOT NULL,
  reading_time DATETIME NOT NULL,
  value DECIMAL(10,3),
  UNIQUE KEY uq_sensor_time (sensor_id, reading_time),
  FOREIGN KEY (sensor_id) REFERENCES sensor(sensor_id)
) ENGINE=InnoDB;

CREATE TABLE threshold (
  indicator VARCHAR(20) NOT NULL,
  asset_class VARCHAR(10) NOT NULL,
  limit_value DECIMAL(10,3) NOT NULL,
  PRIMARY KEY (indicator, asset_class)
) ENGINE=InnoDB;

CREATE TABLE failure_record (
  failure_id INT AUTO_INCREMENT PRIMARY KEY,
  asset_id VARCHAR(20) NOT NULL,
  failed_at DATETIME NOT NULL,
  failure_mode VARCHAR(50),
  FOREIGN KEY (asset_id) REFERENCES asset(asset_id)
) ENGINE=InnoDB;

CREATE TABLE alert (
      alert_id INT AUTO_INCREMENT PRIMARY KEY,
      asset_id VARCHAR(20) NOT NULL,
      indicator VARCHAR(20) NOT NULL,
      alert_type VARCHAR(10) NOT NULL,
      first_reading_time DATETIME NOT NULL,
      last_reading_time DATETIME NOT NULL,
      raised_at DATETIME NOT NULL,
      status VARCHAR(15) NOT NULL DEFAULT 'open',
      false_alarm_reason VARCHAR(200),
      work_order_id INT,
      open_key VARCHAR(45) GENERATED ALWAYS AS
        (IF(status = 'open', CONCAT(asset_id, '|', indicator), NULL)) STORED,
      UNIQUE KEY uq_open_alert (open_key),
      KEY ix_alert_asset_time (asset_id, raised_at),
      CONSTRAINT ck_alert_type CHECK (alert_type IN ('threshold', 'trend')),
      CONSTRAINT ck_alert_status CHECK (status IN ('open', 'confirmed', 'false_alarm')),
      CONSTRAINT fk_alert_asset FOREIGN KEY (asset_id) REFERENCES asset(asset_id)
    ) ENGINE=InnoDB;

CREATE TABLE work_order (
      work_order_id INT AUTO_INCREMENT PRIMARY KEY,
      alert_id INT NOT NULL UNIQUE,
      asset_id VARCHAR(20) NOT NULL,
      priority CHAR(2) NOT NULL,
      created_at DATETIME NOT NULL,
      due_by DATETIME NOT NULL,
      status VARCHAR(15) NOT NULL DEFAULT 'open',
      CONSTRAINT ck_wo_priority CHECK (priority IN ('P1', 'P2', 'P3')),
      CONSTRAINT ck_wo_status CHECK (status IN ('open', 'closed')),
      CONSTRAINT fk_wo_alert FOREIGN KEY (alert_id) REFERENCES alert(alert_id),
      CONSTRAINT fk_wo_asset FOREIGN KEY (asset_id) REFERENCES asset(asset_id)
    ) ENGINE=InnoDB;
    
ALTER TABLE alert ADD CONSTRAINT fk_alert_work_order FOREIGN KEY (work_order_id) REFERENCES work_order(work_order_id);



-- Reference data
INSERT INTO asset (asset_id, name, asset_class, criticality, zone) VALUES
  ('A-101', 'Main feed pump 1', 'II', 'A', 'Zone 1'),
  ('A-102', 'Cooling fan 2', 'II', 'B', 'Zone 1'),
  ('A-103', 'Conveyor drive 3', 'II', 'C', 'Zone 2'),
  ('A-201', 'Packing motor 1', 'I', 'A', 'Zone 2'),
  ('A-202', 'Mixer motor 2', 'I', 'B', 'Zone 3'),
  ('A-203', 'Compressor motor 3', 'I', 'C', 'Zone 3');

INSERT INTO sensor (sensor_id, asset_id, indicator, unit) VALUES
  ('S-A101-VIB', 'A-101', 'vibration_rms', 'mm/s'),
  ('S-A101-TMP', 'A-101', 'temperature', 'deg C'),
  ('S-A101-CUR', 'A-101', 'current', 'A'),
  ('S-A102-VIB', 'A-102', 'vibration_rms', 'mm/s'),
  ('S-A102-TMP', 'A-102', 'temperature', 'deg C'),
  ('S-A102-CUR', 'A-102', 'current', 'A'),
  ('S-A103-VIB', 'A-103', 'vibration_rms', 'mm/s'),
  ('S-A103-TMP', 'A-103', 'temperature', 'deg C'),
  ('S-A103-CUR', 'A-103', 'current', 'A'),
  ('S-A201-VIB', 'A-201', 'vibration_rms', 'mm/s'),
  ('S-A201-TMP', 'A-201', 'temperature', 'deg C'),
  ('S-A201-CUR', 'A-201', 'current', 'A'),
  ('S-A202-VIB', 'A-202', 'vibration_rms', 'mm/s'),
  ('S-A202-TMP', 'A-202', 'temperature', 'deg C'),
  ('S-A202-CUR', 'A-202', 'current', 'A'),
  ('S-A203-VIB', 'A-203', 'vibration_rms', 'mm/s'),
  ('S-A203-TMP', 'A-203', 'temperature', 'deg C'),
  ('S-A203-CUR', 'A-203', 'current', 'A');

INSERT INTO threshold (indicator, asset_class, limit_value) VALUES
  ('vibration_rms', 'II', 7.100),
  ('vibration_rms', 'I', 4.500),
  ('temperature', 'all', 85.000);

INSERT INTO failure_record (asset_id, failed_at, failure_mode) VALUES
  ('A-101', '2026-06-14 10:00:00', 'bearing'),
  ('A-201', '2026-06-20 16:00:00', 'motor winding'),
  ('A-103', '2026-06-25 03:00:00', 'lubrication'),
  ('A-202', '2026-06-08 09:00:00', 'imbalance'),
  ('A-102', '2026-06-29 11:00:00', 'misalignment');

