# Sprint 1 completion plan: Day 7 (fix) and Day 8 to Day 15

Branch: `Anasudheen_pod17_project_sprint1`. Scope: the **Project Task** column of the workbook.
Exclusion applied: **F-04 isolation-forest training (W3D1) is out of scope for now.**

## 0. Verification of Day 1 to Day 7

| Day | Required (project task) | Status | Evidence / note |
|---|---|---|---|
| 1 | Repo, TDD s.20 folder structure, README with problem statement | Done | all folders exist; `docs/` folder from the README was missing -> added |
| 2 | User stories + acceptance criteria F-01..F-08, GitHub Projects board | Stories done | `USER_STORIES.MD` has all 8. The board cannot be checked from the repo, confirm it yourself. README expects `docs/user_stories.md` -> moved there |
| 3 | `config.py` with 8 settings, secrets in `.env` | Done | all 8 settings, `.env` is git-ignored. `.env.example` was missing -> added |
| 4 | `Asset`, `Sensor` classes | Done | runs, cleans input |
| 5 | `Reading` (PK sensor_id+ts), `WindowFeature` | Done | all 9 WindowFeature fields present |
| 6 | `Alert`, `FailureEvent` | Done | all fields present, defaults `status="new"` |
| 7 | `ModelVersion` **and** F-02 window-features pure function | **Half done** | `ModelVersion` is there. The F-02 function was **missing**: `features/windows.py` held the Counter/defaultdict guided exercise. The exercise is preserved in `demos/day07_collections.py`; `windows.py` now has the real F-02 function |

Housekeeping: Git shows 10 files "modified" but the only difference is Windows line endings (CRLF).
Fix once: `git config core.autocrlf true`, then `git status` should be clean.
`README.md` references `requirements.txt` and `data/README.md` -> both added.

## 1. Tonight's schedule (about 5 to 6 hours including breaks)

For every block: read the files first (you must be able to explain them at the review), run
`pytest -v`, then commit. The code is ready in the folder, so the time goes on understanding and testing.

| # | Block | Sheet task | Time box |
|---|---|---|---|
| 0 | Setup: venv, `pip install -r requirements.txt`, autocrlf fix, copy files | - | 15 min |
| 1 | Day 7 fix: F-02 window features function | S1-T21 | 35 min |
| 2 | Day 8: Anomaly alert (F-04 alert rule, R-03) + Evaluation (F-08) pure functions | S1-T24 | 40 min |
| 3 | Day 9: F-01 Sensor data ingestion | S1-T27 | 40 min |
| 4 | Day 10: F-02 sliding windows + F-03 threshold alerts | S1-T30 | 45 min |
| 5 | Day 11: F-05 false alarm budget (F-04 training excluded) | S1-T33 | 30 min |
| 6 | Day 12: F-06 sensor health + F-07 work order | S1-T36 | 40 min |
| 7 | Day 13: F-08 report + enforce R-01, R-02, R-03 | S1-T39 | 35 min |
| 8 | Day 14: enforce R-04..R-08 (pipeline, promotion rule) | S1-T42 | 40 min |
| 9 | Day 15: all tests green, README, demo rehearsal, tag | S1-T45 | 60 min |

## 2. Module map (what to build, by day)

Run `python -m pytest -v` after each block. The test count after each block is in brackets.

### Block 1. Day 7 (fix), S1-T21 [35 tests]
- `timeutils.py`: `to_datetime` helper used everywhere
- `ingest/validity.py`: `is_valid_reading` (vibration 0 to 100, temperature -20 to 150), needed because F-02 uses valid readings only (R-08)
- `features/windows.py`: `compute_window_features` + `mean_of`, `peak_of`, `kurtosis_of`, `slope_per_hour`
- `demos/day07_collections.py`: your existing Day 7 guided code, moved unchanged
- tests: `helpers.py`, `test_windows.py`, `test_validity.py`, `test_entities_records_config.py` (covers Day 3 to Day 7 functions)
- also: `pytest.ini`, `requirements.txt`, `.env.example`, `docs/`, `data/README.md`
- Commit: `S1-T21: Add window feature pure function (F-02)`

### Block 2. Day 8, S1-T24 [52 tests]
- `detection/runs.py`: `find_runs` (N consecutive windows, a missing window breaks the run)
- `detection/alerts.py`: `new_alert` factory
- `detection/anomaly.py`: `is_anomalous` (>= 0.70), `anomaly_alerts` (3 in a row), `attach_scores`, `placeholder_scorer`
- `models/evaluate.py`: `precision_recall` (pure function)
- Commit: `S1-T24: Add anomaly alert and evaluation pure functions`

### Block 3. Day 9, S1-T27 [62 tests]
- `errors.py`: custom exceptions
- `ingest/readings.py`: `build_reading`, `ReadingStore` (PK is sensor_id+ts, no duplicates), `ingest_batch`, `check_sample_rate` (1 Hz)
- `data/simulator.py`: generates demo data
- Commit: `S1-T27: Implement sensor data ingestion (F-01)`

### Block 4. Day 10, S1-T30 [76 tests]
- `features/sliding.py`: `window_ends`, `build_windows` (1-hour window, every 10 minutes)
- `detection/thresholds.py`: `vibration_limit` (Class II 7.1, Class I 4.5), `vibration_alerts`, `temperature_alerts`
- Commit: `S1-T30: Implement sliding feature windows (F-02) and threshold alerts (F-03)`

### Block 5. Day 11, S1-T33 [84 tests]
- `budget/false_alarms.py`: `count_false_alarms`, `is_over_budget`, `threshold_raised_until`, `current_threshold` (0.70 -> 0.75 for 7 days), `create_review_task`
- F-04 isolation forest training: **not built** (excluded)
- Commit: `S1-T33: Implement false alarm budget (F-05)`

### Block 6. Day 12, S1-T36 [98 tests]
- `detection/health.py`: `silent_sensor_alert` (30 min), `stuck_sensor_alert` (60 min), `check_sensor_health`
- `workorders/create.py`: `due_time` (A 24 h, B 72 h, C 7 days), `create_work_order`, `confirm_alert`, `mark_false_alarm`
- Commit: `S1-T36: Implement sensor health (F-06) and work orders (F-07)`

### Block 7. Day 13, S1-T39 [104 tests]
- `models/report.py`: `lead_times_hours`, `median_lead_by_class`, `evaluate_detector` (detector vs threshold baseline)
- `detection/rules.py`: `detect_alerts` enforces R-01, R-02, R-03 together
- Commit: `S1-T39: Add model evaluation report (F-08) and enforce R-01 to R-03`

### Block 8. Day 14, S1-T42 [111 tests]
- `models/train.py`: `should_promote`, `promote` (R-07)
- `pipeline.py`: `run_pipeline` runs everything for one asset: R-08 (invalid excluded), R-04 (silent/stuck), R-05 (budget), R-01..R-03
- R-06 is in `workorders/create.py` (Block 6)
- Optional if time: add type hints to the public functions and run `mypy .`
- Commit: `S1-T42: Enforce R-04 to R-08 in pipeline and model promotion rule`

### Block 9. Day 15, S1-T45
- `main.py`: demo CLI (`python main.py`): simulate, ingest, features, alerts, work order, evaluation
- `pytest -v` fully green (111 tests), update README (status of F-01..F-08, how to run, design decisions, F-04 deferred)
- `git tag sprint1-complete` and push with tags
- Commit: `S1-T45: Add demo, finish README, all tests green`

## 3. Git commands per block

```bash
git add <files of the block>
git commit -m "<message above>"
git push            # push at least after blocks 4, 7 and 9
```
Final: `git tag sprint1-complete && git push --tags`

## 4. Assumptions to check against the TDD (section 15 / 19)

The TDD is not in the repo, so these were chosen sensibly. Confirm each; each is a one-line change.
1. Kurtosis is **Pearson** (normal signal = 3), not excess kurtosis (normal = 0).
2. `vibration_peak` = largest absolute value in the window.
3. `temperature_slope` = least-squares slope in deg C per hour.
4. A true positive alert = same asset fails within `HORIZON_DAYS = 14` after the alert (`models/evaluate.py`).
5. The alert table has no closed-at column, so `raised_at` is used as the false-alarm time.
6. A run of 3 windows raises **one** alert, not one per extra window.
7. Current has no validity range in F-01, so any real number is valid.
8. `DATABASE_URL` default is PostgreSQL (README table). Sprint 2 uses MySQL, so check TDD s.19.
9. The anomaly score is supplied from outside. `placeholder_scorer` is a **stand-in, not a model**; say so in the demo.

## 5. Five viva answers (rehearse aloud)

1. **Why pure functions?** Same input always gives the same output, no hidden state, so they are easy to test (`compute_window_features`, `precision_recall`, `find_runs`).
2. **Why 3 consecutive windows?** One noisy window must not trigger a work order (T-02); a gap in the data breaks the run (`find_runs` with window times).
3. **How are invalid readings handled?** They are stored with `valid=False` but `ReadingStore.get` skips them, so features and alerts never see them (R-08).
4. **How is the false alarm budget enforced?** Count false alarms in the last 7 days; more than 2 raises the anomaly threshold by 0.05 for 7 days and creates a review task (R-05).
5. **How do you know it works?** 111 pytest tests, one per rule boundary (7.1 vs 7.2, 29 vs 30 minutes, equal recall is not promotion) plus an end-to-end demo.

## 6. Final checklist before External Review #1

- [ ] `pytest -v` all green, `python main.py` runs
- [ ] 8 user stories are on the GitHub Projects board
- [ ] `.env` not committed, `.env.example` committed
- [ ] README updated, tag `sprint1-complete` pushed
- [ ] You can explain every file without looking at it
