"""Money comparisons, Vector operators and iterable Playlist."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Money:
    amount: float
    currency: str = "INR"
    def __str__(self): return f"{self.currency} {self.amount:.2f}"
    def __repr__(self): return f"Money(amount={self.amount!r}, currency={self.currency!r})"
    def __eq__(self, other):
        return isinstance(other, Money) and (self.amount,self.currency)==(other.amount,other.currency)
    def __lt__(self, other):
        if not isinstance(other, Money) or self.currency != other.currency: return NotImplemented
        return self.amount < other.amount

@dataclass(frozen=True)
class Vector:
    x: float
    y: float
    def __add__(self, other): return Vector(self.x+other.x, self.y+other.y)
    def __sub__(self, other): return Vector(self.x-other.x, self.y-other.y)
    def __mul__(self, scalar: float): return Vector(self.x*scalar, self.y*scalar)
    __rmul__ = __mul__

class Playlist:
    def __init__(self, tracks): self.tracks = list(tracks)
    def __len__(self): return len(self.tracks)
    def __iter__(self): return iter(self.tracks)
    def __contains__(self, track): return track in self.tracks

if __name__ == "__main__":
    print(str(Money(120)), repr(Money(120)))
    print(sorted([Money(20),Money(5),Money(10)]))
    print(Vector(1,2)+Vector(3,4), Vector(5,7)-Vector(1,2), Vector(2,3)*3)
    playlist = Playlist(["Song A","Song B"])
    print(len(playlist), list(playlist), "Song A" in playlist)
