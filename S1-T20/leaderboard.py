from collections import namedtuple

Player = namedtuple("Player", ["name", "score"])

players = [
    Player("A", 85),
    Player("B", 92),
    Player("C", 78),
    Player("D", 95)
]

def get_score(player):
    return player.score

leaderboard = sorted(players, key=get_score, reverse=True)

print("Leaderboard")

rank = 1

for player in leaderboard:
    print(f"{rank}. {player.name} - {player.score}")
    rank += 1