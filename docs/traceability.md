# Traceability matrix

| Requirement | Description | Test ID | Test(s) | Status |
|---|---|---|---|---|
| BR-01 | Each asset class has agreed limits (threshold table) | - | `test_class_i_asset_uses_the_lower_limit`, `test_temperature_limit_is_85_for_every_class`, `test_row_counts_match_the_dataset` | Passed |
| BR-02 | Alert only after 3 readings in a row beyond the limit | T-01, T-02 | `test_T01_threshold_alert`, `test_T02_not_enough_readings`, `test_a_gap_in_time_breaks_the_run`, `test_value_equal_to_the_limit_is_not_above` | Passed |
| BR-03 | One work order per confirmed alert, due time from criticality | T-08, T-09 | `test_T08_work_order_due_time`, `test_T09_no_second_work_order` | Passed |
| BR-04 | Silent sensors are shown as silent, never healthy | T-07 | `test_T07_silent_sensor`, `test_silent_takes_priority_over_watch`, `test_a_null_latest_reading_does_not_count_as_alive`, `test_silent_sensor_and_asset_at_the_as_of_time` | Passed |

| Feature | Endpoint | Tests |
|---|---|---|
| F-01 Read readings | `GET /api/assets/{id}/readings` | T-04, `test_readings_*`, `test_invalid_readings_are_counted_and_not_used` |
| F-02 Threshold rule | `POST /api/rules/run` | T-01, T-02, T-03, `test_run_of_three_above_the_limit` |
| F-03 Trend rule | `POST /api/rules/run` | T-05, T-06, `test_trend_*` |
| F-04 Alert review | `GET /api/alerts`, `POST .../false-alarm` | `test_alerts_*`, `test_false_alarm_*` |
| F-05 Work orders | `POST .../confirm` | T-08, T-09, `test_confirm_*` |
| F-06 Sensor health | `GET /api/health/sensors`, `GET /api/assets` | T-07, `test_assets_list_health_ok_watch_silent` |
| F-07 Detection summary | `GET /api/report/detection` | T-10, `test_detection_summary_matches_a_hand_count` |
| Extra: Asset CRUD | `POST/GET/PATCH/DELETE /api/assets` | `tests/test_crud.py`, `test_crud_cycle_leaves_the_provided_data_unchanged`, `test_provided_assets_cannot_be_deleted_or_changed` |

| Acceptance criterion | Covered by |
|---|---|
| AC-01 three readings above the limit give one alert and a work order can be confirmed | T-01, T-09 |
| AC-02 no second alert while one is open | T-03 |
| AC-03 no readings in 30 minutes gives a silent sensor | T-07 |
| AC-04 a confirmed alert on a criticality A asset is due within 24 hours | T-08 |
