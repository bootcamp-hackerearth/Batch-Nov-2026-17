class Playlist:
    def __init__(self, songs):
        self.songs = songs

    def __len__(self):
        return len(self.songs)

    def __iter__(self):
        return iter(self.songs)

    def __contains__(self, song):
        return song in self.songs


playlist = Playlist([
    "Perfect",
    "Until I Found You",
    "Enchanted"
])

print("Total songs:", len(playlist))

print("\nPlaylist:")

for song in playlist:
    print(song)

print("\nIs Perfect available?", "Perfect" in playlist)
print("Is Believer available?", "Believer" in playlist)