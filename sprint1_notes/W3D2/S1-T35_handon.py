"""S1-T35 | Day 12 hands-on: dunder methods (Money, Vector, Playlist)."""
from functools import total_ordering


@total_ordering
class Money:
    def __init__(self, cents: int, currency: str = "INR"):
        self.cents, self.currency = cents, currency

    def __repr__(self) -> str:
        return f"Money({self.cents}, {self.currency!r})"

    def __str__(self) -> str:
        return f"{self.cents / 100:.2f} {self.currency}"

    def __eq__(self, other) -> bool:
        return (self.cents, self.currency) == (other.cents, other.currency)

    def __lt__(self, other) -> bool:
        return self.cents < other.cents

    def __hash__(self) -> int:
        return hash((self.cents, self.currency))

    def __add__(self, other: "Money") -> "Money":
        return Money(self.cents + other.cents, self.currency)


class Vector:
    def __init__(self, x: float, y: float):
        self.x, self.y = x, y

    def __repr__(self) -> str:
        return f"Vector({self.x}, {self.y})"

    def __eq__(self, other) -> bool:
        return (self.x, self.y) == (other.x, other.y)

    def __add__(self, o: "Vector") -> "Vector":
        return Vector(self.x + o.x, self.y + o.y)

    def __sub__(self, o: "Vector") -> "Vector":
        return Vector(self.x - o.x, self.y - o.y)

    def __mul__(self, k: float) -> "Vector":
        return Vector(self.x * k, self.y * k)

    def __abs__(self) -> float:
        return (self.x ** 2 + self.y ** 2) ** 0.5


class Playlist:
    def __init__(self, *songs: str):
        self._songs = list(songs)

    def __len__(self) -> int:
        return len(self._songs)

    def __getitem__(self, i):
        return self._songs[i]

    def __iter__(self):
        return iter(self._songs)

    def __contains__(self, song: str) -> bool:
        return song in self._songs


if __name__ == "__main__":
    prices = [Money(500), Money(150), Money(900)]
    print(sorted(prices), "|", str(prices[0] + prices[1]))
    print(Money(100) == Money(100), Money(100) < Money(200))
    v = Vector(1, 2) + Vector(3, 4) * 2
    print(v, abs(Vector(3, 4)))
    p = Playlist("a", "b", "c")
    print(len(p), p[1], "b" in p, list(p))
