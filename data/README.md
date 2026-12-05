# Data source

No real plant data is available, so `data/simulator.py` generates it:

- 1 reading per second per sensor (F-01: "1 Hz or better")
- vibration RMS (mm/s), bearing temperature (deg C), motor current (A)
- healthy at first, then vibration and temperature drift upwards (`degrade_after_minutes`)
- a glitch value (-5) is injected now and then to demonstrate rule R-08 (invalid readings)
- same `seed` -> same data, so tests are repeatable

`maintenance_report.txt` is a small text file used by the Day 7 word-frequency exercise.
