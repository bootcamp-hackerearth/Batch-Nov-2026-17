num = [10, 20, 30, 40]
print("Original list:", num)

num.append(50)
print("After append:", num)

num.insert(1, 15)
print("After insert:", num)

num.remove(30)
print("After remove:", num)

num.pop()
print("After pop:", num)

num.sort()
print("Sorted list:", num)

ref = num
ref.append(60)

print("Original list:", num)
print("Reference list:", ref)

copied_list = num.copy()
copied_list.append(70)

print("Original list:", num)
print("Copied list:", copied_list)