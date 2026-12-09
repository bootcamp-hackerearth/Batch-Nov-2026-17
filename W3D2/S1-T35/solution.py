from functools import total_ordering

@total_ordering
class Money:
    def __init__(self, amount, currency="INR"):
        self.amount, self.currency = round(float(amount), 2), currency
    def __repr__(self): return f"Money({self.amount!r}, {self.currency!r})"
    def __str__(self): return f"{self.currency} {self.amount:.2f}"
    def __eq__(self, other):
        return isinstance(other, Money) and (self.amount,self.currency)==(other.amount,other.currency)
    def __lt__(self, other):
        if self.currency != other.currency: raise ValueError("Cannot compare currencies")
        return self.amount < other.amount

class Vector:
    def __init__(self, x, y): self.x, self.y = x, y
    def __add__(self, other): return Vector(self.x+other.x, self.y+other.y)
    def __sub__(self, other): return Vector(self.x-other.x, self.y-other.y)
    def __mul__(self, scalar): return Vector(self.x*scalar, self.y*scalar)
    def __repr__(self): return f"Vector({self.x}, {self.y})"

class Playlist:
    def __init__(self, songs=()): self._songs = list(songs)
    def __len__(self): return len(self._songs)
    def __iter__(self): return iter(self._songs)
    def __contains__(self, song): return song in self._songs

if __name__ == "__main__":
    print(sorted([Money(100), Money(50), Money(75)]))
    print(Vector(2,3)+Vector(4,5), Vector(2,3)*3)
    playlist = Playlist(["Song A", "Song B"])
    print(len(playlist), list(playlist), "Song A" in playlist)
