# Day 5 Notes: Lists & Sequences

- List (`list`): An ordered, mutable collection of items created with square brackets like `scores = [85, 92, 67]`. You can access or slice elements (`scores[0]`, `scores[-1]`, `scores[1:4]`), change items in place, and mutate using methods like `append()`, `insert()`, `extend()`, `pop()`, and `remove()`—remembering that mutating methods change the list in place and return `None`.
- Sorting (`sort()` vs `sorted()`): `list.sort()` sorts a list in place and returns `None`, while `sorted()` returns a new sorted list without changing the original. Both support `key=` (such as `lambda t: t["score"]` or tuple keys for tiebreakers) and `reverse=True`.
- Copying (`b = a` vs `copy()` vs `copy.deepcopy()`): Writing `b = a` only adds another label to the same list object, so changes through one show up in the other. Use `.copy()` or `[:]` for a shallow copy, and `copy.deepcopy()` when nested mutable objects inside the list must stay completely separate.
- Iteration & Checks (`enumerate()`, `zip()`, `any()`, `all()`): Use `enumerate(..., start=1)` to get position/rank alongside each item without a manual counter, `zip()` to pair sequences in parallel, and `any()` or `all()` with generator expressions for clean short-circuit checks.
- Double-Ended Queue (`collections.deque`): A sequence from `collections` that supports fast `O(1)` additions and removals on both ends (`append`, `appendleft`, `pop`, `popleft`) and fixed-size rolling history windows via `maxlen`.

## How This Fits MFG-CP-05

- Lists, sorting & copying: Cleanly store ordered records, sort results predictably without accidentally mutating data you still need in its original order, and use `copy.deepcopy()` for nested structures.
- `enumerate()`, `zip()`, `any()`, `all()` & `deque`: Pair related items, track ranks or positions cleanly, run condition checks across items, and maintain queues or fixed-size recent history buffers.
