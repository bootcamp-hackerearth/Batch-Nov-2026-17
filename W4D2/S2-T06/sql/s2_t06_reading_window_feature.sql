-- S2-T06: reading and window_feature tables
-- IMPORTANT: Match VARCHAR(64) below to the exact parent key types in your DB.
-- Do not drop or recreate the existing asset or sensor tables.

CREATE TABLE IF NOT EXISTS reading (
    sensor_id VARCHAR(64) NOT NULL,
    ts DATETIME(6) NOT NULL,
    value DOUBLE NOT NULL,
    valid BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (sensor_id, ts),
    CONSTRAINT fk_reading_sensor
        FOREIGN KEY (sensor_id) REFERENCES sensor(sensor_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS window_feature (
    asset_id VARCHAR(64) NOT NULL,
    window_end DATETIME(6) NOT NULL,
    vibration_rms DOUBLE NULL,
    vibration_peak DOUBLE NULL,
    vibration_kurtosis DOUBLE NULL,
    temperature_mean DOUBLE NULL,
    temperature_slope DOUBLE NULL,
    current_mean DOUBLE NULL,
    anomaly_score DOUBLE NULL,
    PRIMARY KEY (asset_id, window_end),
    CONSTRAINT fk_window_feature_asset
        FOREIGN KEY (asset_id) REFERENCES asset(asset_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- Verification
SHOW TABLES;
DESCRIBE reading;
DESCRIBE window_feature;
SHOW CREATE TABLE reading;
SHOW CREATE TABLE window_feature;
