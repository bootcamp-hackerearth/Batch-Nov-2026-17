"""Shared rule: N consecutive 10-minute windows (R-01, R-02, R-03)."""
from datetime import timedelta

from timeutils import to_datetime

WINDOWS_NEEDED = 3
STEP = timedelta(minutes=10)


def find_runs(flags, needed=WINDOWS_NEEDED, window_ends=None):
    """Indexes where a run of consecutive True flags reaches `needed`.

    A run is reported once. If window_ends is given, a gap bigger than
    10 minutes between windows breaks the run (missing data is not a trend).
    """
    hits = []
    run = 0
    previous_end = None

    for index, flag in enumerate(flags):
        if window_ends is not None:
            current_end = to_datetime(window_ends[index])
            if previous_end is not None and current_end - previous_end != STEP:
                run = 0
            previous_end = current_end

        run = run + 1 if flag else 0
        if run == needed:
            hits.append(index)

    return hits
