# Sprint 1 Test Results

Command:

```bash
python -m pytest -q
```

Result during package preparation: **49 passed**.

Coverage areas:
- Reading validation, duplicate sensor/timestamp handling and invalid timestamp rejection
- One-hour feature calculations and invalid-reading exclusion
- Three-window threshold persistence and anomaly alerting
- Isolation Forest training data gate and bounded anomaly score
- Silent/stuck sensor checks and persisted health alerts
- False-alarm budget behaviour and work-order due dates
- Labelled-failure evaluation and model-promotion rule
- JSON storage and CLI behaviour

Run the command again after making changes or before pushing the branch.
