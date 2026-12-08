from collections import Counter

file = open("S1-T20/sample.txt", "r")
text = file.read()
file.close()

words = text.lower().split()
word_count = Counter(words)

print("Top 10 words:")

for word, count in word_count.most_common(10):
    print(word, ":", count)