from detection.runs import find_runs
from tests.helpers import make_feature


def test_find_runs_reports_each_run_once():
    flags = [True, True, True, True, False, True, True, True]
    assert find_runs(flags, 3) == [2, 7]


def test_a_gap_between_windows_breaks_the_run():
    features = [make_feature(0), make_feature(10), make_feature(30)]   # 20 min gap
    ends = [f.window_end for f in features]
    assert find_runs([True, True, True], 3, ends) == []
    assert find_runs([True, True, True], 3) == [2]                     # without times: a run


def test_unbroken_windows_every_10_minutes_make_a_run():
    features = [make_feature(0), make_feature(10), make_feature(20)]
    assert find_runs([True, True, True], 3, [f.window_end for f in features]) == [2]
