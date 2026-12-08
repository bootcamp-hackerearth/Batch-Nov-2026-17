from collections import Counter, defaultdict, namedtuple
from pathlib import Path
import re

def character_count(text):
    return Counter(text)

def group_by_asset(readings):
    grouped = defaultdict(list)
    for reading in readings:
        grouped[reading["asset_id"]].append(reading)
    return grouped

def top_words(path, limit=10):
    text = Path(path).read_text(encoding="utf-8").lower()
    words = re.findall(r"[a-z0-9']+", text)
    return Counter(words).most_common(limit)

Score = namedtuple("Score", "name points")

def leaderboard(rows):
    return sorted((Score(name, points) for name, points in rows),
                  key=lambda item:item.points, reverse=True)

if __name__ == "__main__":
    print(character_count("condition monitoring"))
    print(leaderboard([("Asha", 88), ("Bala", 95), ("Chen", 91)]))
