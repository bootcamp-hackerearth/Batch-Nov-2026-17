# Sprint 1 Manual Test Log Template

Run the CLI option 2 (F-01) and record five valid and five invalid cases from the supplied dataset.

| Case | Asset | Indicator | Expected | Actual | Pass/Fail |
|---|---|---|---|---|---|
| V-01 | A-101 | vibration_rms | Valid value displayed | Fill during execution | |
| V-02 | A-102 | vibration_rms | Valid value displayed | Fill during execution | |
| V-03 | A-201 | temperature | Valid value displayed | Fill during execution | |
| V-04 | A-202 | current | Valid value displayed | Fill during execution | |
| V-05 | A-103 | temperature | Valid value displayed | Fill during execution | |
| I-01 | Dataset row with NULL | matching indicator | Excluded and counted | Fill during execution | |
| I-02 | Dataset row with -1 | matching indicator | Excluded and counted | Fill during execution | |
| I-03 | Unknown asset | vibration_rms | Empty result / clear message | Fill during execution | |
| I-04 | Invalid indicator | invalid | Rejected with clear message | Fill during execution | |
| I-05 | Start after end | vibration_rms | Rejected with clear message | Fill during execution | |

Do not fill in actual results until the cases have been run.
