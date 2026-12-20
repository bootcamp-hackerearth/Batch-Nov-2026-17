-- MFG-CP-05 Sprint 2 application-owned DDL (MySQL 8).
-- Load the five source tables first using MFG-CP-05_condition_dataset.sql.
USE condition_db;

CREATE TABLE IF NOT EXISTS alert (
    alert_id INT AUTO_INCREMENT PRIMARY KEY,
    asset_id VARCHAR(20) NOT NULL,
    indicator VARCHAR(20) NOT NULL,
    alert_type VARCHAR(10) NOT NULL,
    first_reading_time DATETIME NOT NULL,
    raised_at DATETIME NOT NULL,
    status VARCHAR(15) NOT NULL DEFAULT 'open',
    false_alarm_reason VARCHAR(200) NULL,
    work_order_id INT NULL UNIQUE,
    CONSTRAINT fk_alert_asset FOREIGN KEY (asset_id) REFERENCES asset(asset_id),
    CONSTRAINT chk_alert_type CHECK (alert_type IN ('threshold', 'trend')),
    CONSTRAINT chk_alert_status CHECK (status IN ('open', 'confirmed', 'false_alarm'))
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS work_order (
    work_order_id INT AUTO_INCREMENT PRIMARY KEY,
    alert_id INT NOT NULL UNIQUE,
    asset_id VARCHAR(20) NOT NULL,
    priority CHAR(2) NOT NULL,
    created_at DATETIME NOT NULL,
    due_by DATETIME NOT NULL,
    status VARCHAR(15) NOT NULL DEFAULT 'open',
    CONSTRAINT fk_work_order_alert FOREIGN KEY (alert_id) REFERENCES alert(alert_id),
    CONSTRAINT fk_work_order_asset FOREIGN KEY (asset_id) REFERENCES asset(asset_id),
    CONSTRAINT chk_work_order_priority CHECK (priority IN ('P1', 'P2', 'P3')),
    CONSTRAINT chk_work_order_status CHECK (status IN ('open', 'closed'))
) ENGINE=InnoDB;

-- Add reverse reference after work_order exists (the design documents both links).
ALTER TABLE alert
    ADD CONSTRAINT fk_alert_work_order
    FOREIGN KEY (work_order_id) REFERENCES work_order(work_order_id);

CREATE INDEX ix_alert_open_asset_indicator ON alert(asset_id, indicator, status);
CREATE INDEX ix_alert_raised_at ON alert(raised_at);
