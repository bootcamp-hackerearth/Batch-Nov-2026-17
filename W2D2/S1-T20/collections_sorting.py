"""Counter, defaultdict, file word frequency, namedtuple leaderboard."""
from collections import Counter, defaultdict, namedtuple
from pathlib import Path
import re

def character_count(text: str) -> Counter:
    return Counter(text)

def group_by_asset(records: list[dict]) -> dict[str, list[dict]]:
    grouped = defaultdict(list)
    for record in records: grouped[record["asset_id"]].append(record)
    return dict(grouped)

def top_words(path: str, limit: int = 10) -> list[tuple[str,int]]:
    counts = Counter()
    with Path(path).open(encoding="utf-8") as file:
        for line in file:
            counts.update(re.findall(r"[a-zA-Z]+", line.lower()))
    return counts.most_common(limit)

Score = namedtuple("Score", "name points")
def leaderboard(scores: list[Score]) -> list[Score]:
    return sorted(scores, key=lambda item: item.points, reverse=True)

if __name__ == "__main__":
    sample = Path("sample_text.txt")
    sample.write_text("motor bearing motor pump bearing motor\n", encoding="utf-8")
    print(character_count("condition"))
    print(group_by_asset([{"asset_id":"M1","v":3},{"asset_id":"M1","v":4},{"asset_id":"M2","v":5}]))
    print(top_words(str(sample)))
    print(leaderboard([Score("Anu",80),Score("Bala",95),Score("Devi",88)]))
