s1_id = [101, 102, 103, 104]
s2_id = [103, 104, 105, 106]

s1 = set(s1_id)
s2 = set(s2_id)

print("Union:", s1 | s2)
print("Intersection:", s1 & s2)
print("Difference (Set 1 - Set 2):", s1 - s2)
print("Difference (Set 2 - Set 1):", s2 - s1)
print("Symmetric difference:", s1 ^ s2)