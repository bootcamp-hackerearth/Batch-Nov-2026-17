"""Pure tests: also runnable with the standard library, without Flask/pytest."""

from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
import importlib.util
import sys
import unittest

spec = importlib.util.spec_from_file_location(
    "condition_logic", Path(__file__).parents[1] / "app/logic.py"
)
logic = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = logic
spec.loader.exec_module(logic)
BASE = datetime(2026, 6, 1)
STEP = timedelta(minutes=10)


def rows(values):
    return [(BASE + i * STEP, Decimal(str(value))) for i, value in enumerate(values)]


class RuleTests(unittest.TestCase):
    def test_t01_threshold(self):
        result = logic.rule_episodes(rows([7.2] * 3), Decimal("7.1"))
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].event.kind, "threshold")
        self.assertEqual(result[0].event.first_reading_time, BASE)
        self.assertEqual(result[0].event.raised_at, BASE + 2 * STEP)

    def test_t02_threshold_insufficient(self):
        for values in ([7.2, 7.2, 7], [7.1] * 3, [7.2] * 2):
            with self.subTest(values=values):
                self.assertEqual(logic.rule_episodes(rows(values), Decimal("7.1")), [])

    def test_gap_and_invalid_break_streak(self):
        self.assertEqual(
            logic.rule_episodes(
                [(BASE, 8), (BASE + 2 * STEP, 8), (BASE + 3 * STEP, 8)], 7.1
            ),
            [],
        )

    def test_t04_ranges(self):
        for indicator, value, expected in [
            ("vibration_rms", -1, False),
            ("vibration_rms", 100, True),
            ("temperature", None, False),
            ("temperature", -20, True),
            ("temperature", 150, True),
            ("temperature", 151, False),
            ("current", 501, False),
            ("current", 0, True),
            ("vibration_rms", float("nan"), False),
            ("vibration_rms", float("inf"), False),
        ]:
            with self.subTest(indicator=indicator, value=value):
                self.assertEqual(logic.valid(indicator, value), expected)

    def test_t05_trend(self):
        result = logic.rule_episodes(rows([10] * 144 + [14] * 6), None)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].event.kind, "trend")
        self.assertEqual(result[0].event.raised_at, BASE + 149 * STEP)

    def test_t06_no_trend(self):
        for values in (
            [10] * 144 + [12] * 6,
            [10] * 144 + [13] * 6,
            [10] * 149,
            [0] * 144 + [5] * 6,
        ):
            with self.subTest(values=values[-6:]):
                self.assertEqual(logic.rule_episodes(rows(values), None), [])

    def test_t07_health(self):
        for mins, expected in [(30, "ok"), (35, "silent"), (0, "ok")]:
            self.assertEqual(
                logic.sensor_status(BASE - timedelta(minutes=mins), BASE), expected
            )
        self.assertEqual(logic.sensor_status(None, BASE), "silent")

    def test_t08_due(self):
        for c, p, h in [("A", "P1", 24), ("B", "P2", 72), ("C", "P3", 168)]:
            self.assertEqual(logic.order_terms(c, BASE), (p, BASE + timedelta(hours=h)))

    def test_overlap_after_review_and_new_episode(self):
        rr = rows([8, 8, 8, 8, 2, 8, 8, 8])
        first = logic.choose_event(rr, BASE, BASE + 3 * STEP, 7.1)
        self.assertIsNone(
            logic.choose_event(rr, BASE + STEP, BASE + 3 * STEP, 7.1, [first.raised_at])
        )
        later = logic.choose_event(rr, BASE, BASE + 7 * STEP, 7.1, [first.raised_at])
        self.assertEqual(later.first_reading_time, BASE + 5 * STEP)

    def test_overlap_threshold_and_trend_treated_as_one_problem(self):
        rr = rows([2] * 144 + [2, 2, 2, 8, 8, 8, 8] + [2] * 8)
        event = logic.choose_event(rr, BASE, rr[-1][0], 7.1)
        self.assertEqual(event.kind, "threshold")
        # After review the same history cannot create a second trend alert.
        self.assertIsNone(
            logic.choose_event(rr, BASE, rr[-1][0], 7.1, [event.raised_at])
        )

        early = BASE + 148 * STEP
        self.assertIsNone(logic.choose_event(rr, BASE, early, 7.1, [event.raised_at]))

    def test_unrelated_earlier_trend_not_suppressed(self):
        rr = rows([2] * 144 + [4] * 6 + [2] * 160 + [8] * 3)
        episode = logic.rule_episodes(rr, 7.1)
        self.assertEqual([e.event.kind for e in episode], ["trend", "threshold"])
        self.assertEqual(logic.choose_event(rr, BASE, rr[-1][0], 7.1).kind, "trend")

    def test_outside_window_cannot_qualify(self):
        rr = rows([8, 8, 8])
        self.assertIsNone(logic.choose_event(rr, BASE + STEP, rr[-1][0], 7.1))


if __name__ == "__main__":
    unittest.main()
