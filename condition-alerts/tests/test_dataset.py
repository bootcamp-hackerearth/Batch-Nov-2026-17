"""Independent checks of the supplied SQL file and pure rule functions."""

from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path
import hashlib
import re
import unittest
from test_logic import logic

EXPECTED_SHA256 = "b6f2abd8c27eae0ec81dae1c9b7b8e98df9225c38427b7e9ae2262addecad74d"
START = datetime(2026, 6, 1)
END = datetime(2026, 6, 30, 10)


def load_fixture():
    path = Path(__file__).parents[1] / "sql/dataset.sql"
    raw = path.read_bytes()
    groups = defaultdict(list)
    invalid = total = 0
    for sid, t, v in re.findall(
        r"\('(S-A\d+-(?:VIB|TMP|CUR))', "
        r"'(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)', (NULL|-?\d+(?:\.\d+)?)\)",
        raw.decode(),
    ):
        total += 1
        value = None if v == "NULL" else Decimal(v)
        indicator = {"VIB": "vibration_rms", "TMP": "temperature", "CUR": "current"}[
            sid[-3:]
        ]
        if logic.valid(indicator, value):
            groups[sid].append((datetime.fromisoformat(t), value))
        else:
            invalid += 1
    return raw, groups, total, invalid


def limit(sid):
    return (
        Decimal("85")
        if sid.endswith("TMP")
        else Decimal("7.1" if sid[3] == "1" else "4.5") if sid.endswith("VIB") else None
    )


class DatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw, cls.groups, cls.total, cls.invalid = load_fixture()

    def test_exact_dataset(self):
        self.assertEqual(hashlib.sha256(self.raw).hexdigest(), EXPECTED_SHA256)
        self.assertEqual((self.total, self.invalid, len(self.groups)), (76245, 2, 18))

    def test_expected_official_events(self):
        events = {}
        for sid, rr in self.groups.items():
            event = logic.choose_event(rr, START, END, limit(sid))
            if event:
                events[sid] = event
        self.assertEqual(set(events), {"S-A101-VIB", "S-A102-VIB", "S-A201-VIB"})
        self.assertEqual(
            events["S-A101-VIB"].first_reading_time, datetime(2026, 6, 12, 8)
        )
        self.assertEqual(events["S-A101-VIB"].raised_at, datetime(2026, 6, 12, 8, 20))
        self.assertEqual(events["S-A102-VIB"].raised_at, datetime(2026, 6, 27, 14, 20))
        for sid, event in events.items():
            self.assertIsNone(
                logic.choose_event(
                    self.groups[sid], START, END, limit(sid), [event.raised_at]
                )
            )

    def test_official_overlap(self):
        rr = self.groups["S-A101-VIB"]
        self.assertIsNone(
            logic.choose_event(
                rr,
                datetime(2026, 6, 12, 8, 10),
                datetime(2026, 6, 12, 8, 30),
                limit("S-A101-VIB"),
                [datetime(2026, 6, 12, 8, 20)],
            )
        )

    def test_silence(self):
        self.assertEqual(
            [
                sid
                for sid, rr in self.groups.items()
                if logic.sensor_status(rr[-1][0], END) == "silent"
            ],
            ["S-A202-TMP"],
        )
