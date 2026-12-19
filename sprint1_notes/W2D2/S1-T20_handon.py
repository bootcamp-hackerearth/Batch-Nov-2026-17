"""S1-T20 | Day 7 hands-on: Counter, defaultdict, word-frequency counter, sorting."""
import re
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

# --- Counter ------------------------------------------------------------------
print(Counter("condition monitoring").most_common(3))

# --- defaultdict(list) --------------------------------------------------------
students = [("Asha", "Python"), ("Ben", "SQL"), ("Chen", "Python")]
by_course = defaultdict(list)
for name, course in students:
    by_course[course].append(name)
print(dict(by_course))


# --- word-frequency counter for a text file -----------------------------------
def word_frequency(path: str, top: int = 5) -> list:
    """Return the `top` most common words in a text file."""
    text = Path(path).read_text(encoding="utf-8").lower()
    words = re.findall(r"[a-z']+", text)
    return Counter(words).most_common(top)


# --- sorting ------------------------------------------------------------------
alerts = [
    {"asset": "P1", "raised_at": "2026-12-01T10:00"},
    {"asset": "P2", "raised_at": "2026-11-30T08:00"},
]
newest_first = sorted(alerts, key=lambda a: a["raised_at"], reverse=True)

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        sample = Path(tmp) / "sample.txt"
        sample.write_text("the bearing is hot. The bearing is noisy, the motor is fine.")
        print(word_frequency(str(sample), top=3))
    print([a["asset"] for a in newest_first])
