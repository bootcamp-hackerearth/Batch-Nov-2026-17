-- S2-T09: Alert and Failure Event tables
-- IMPORTANT: Check asset.asset_id type first. These examples use VARCHAR(64).
-- Change both child asset_id columns to exactly match the existing parent column.

CREATE TABLE alert (
    alert_id CHAR(36) NOT NULL,
    asset_id VARCHAR(64) NOT NULL,
    type VARCHAR(32) NOT NULL,
    indicator VARCHAR(64) NOT NULL,
    raised_at DATETIME(6) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'new',
    work_order_id VARCHAR(64) NULL,
    reviewed_by VARCHAR(100) NULL,
    PRIMARY KEY (alert_id),
    CONSTRAINT fk_alert_asset
        FOREIGN KEY (asset_id) REFERENCES asset(asset_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CONSTRAINT chk_alert_type
        CHECK (type IN ('threshold', 'anomaly', 'sensor_silent', 'sensor_stuck')),
    CONSTRAINT chk_alert_status
        CHECK (status IN ('new', 'confirmed', 'false_alarm', 'auto_closed'))
) ENGINE=InnoDB;

CREATE TABLE failure_event (
    failure_id CHAR(36) NOT NULL,
    asset_id VARCHAR(64) NOT NULL,
    failed_at DATETIME(6) NOT NULL,
    failure_mode VARCHAR(32) NOT NULL,
    PRIMARY KEY (failure_id),
    CONSTRAINT fk_failure_event_asset
        FOREIGN KEY (asset_id) REFERENCES asset(asset_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CONSTRAINT chk_failure_mode
        CHECK (failure_mode IN ('bearing', 'imbalance', 'misalignment', 'lubrication', 'other'))
) ENGINE=InnoDB;
