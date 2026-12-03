
# MFG-CP-05 - Project Configuration

# Database configuration
# Retained from the Technical Design Document.
# The current CLI implementation uses JSON and CSV files.
DATABASE_URL = "postgresql://localhost/condition"

# Vibration threshold limits (mm/s)
VIB_LIMIT_CLASS_II = 7.1
VIB_LIMIT_CLASS_I = 4.5

# Bearing temperature threshold (Celsius)
TEMP_LIMIT_C = 85

# Anomaly detection score threshold
ANOMALY_SCORE = 0.70

# Sensor health monitoring (minutes)
SILENT_MINUTES = 30
STUCK_MINUTES = 60

# Maximum false alarms allowed per asset per week
FALSE_ALARM_BUDGET_WEEK = 2
