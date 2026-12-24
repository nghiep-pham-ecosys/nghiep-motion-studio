"""Delete from a hash table with linear probing: the bug, the marker, the second bug, and the clean-up.

Run: python3 tombstones.py   (standard library only, under a second)

Written for this video. The keys are whole numbers, and the home slot of a key is key % size.
"""
EMPTY, DELETED = "_", "DEL"


def walk(table, key):
    """The slots to look at for a key: from its home slot on, each slot once."""
    home = key % len(table)
    return [(home + step) % len(table) for step in range(len(table))]


def find(table, key):
    """Return (slot or None, number of slots looked at). Only an EMPTY slot ends the search early."""
    for looked, slot in enumerate(walk(table, key), 1):
        if table[slot] == key:
            return slot, looked
        if table[slot] == EMPTY:
            return None, looked
    return None, len(table)


def put_too_early(table, key):
    """Bug: takes the first free slot or marker, and never asks if the key is further on."""
    for slot in walk(table, key):
        if table[slot] in (EMPTY, DELETED, key):
            table[slot] = key
            return


def put(table, key):
    """Remember the first marker, but walk on until the key or an EMPTY slot."""
    marker = None
    for slot in walk(table, key):
        if table[slot] == key:
            return
        if table[slot] == DELETED and marker is None:
            marker = slot
        if table[slot] == EMPTY:
            table[slot if marker is None else marker] = key
            return
    if marker is None:
        raise OverflowError("the table is full")
    table[marker] = key


def rebuild(table, size):
    """A new table with the living keys only. The markers stay behind."""
    new = [EMPTY] * size
    for item in table:
        if item not in (EMPTY, DELETED):
            put(new, item)
    return new


def show(label, table):
    print(f"{label:<22}" + " ".join(f"{item!s:>3}" for item in table))


def churn(size, rounds):
    """Keep 1 key; add and delete `rounds` others, one after the other."""
    table = [EMPTY] * size
    put(table, 0)
    for key in range(1, rounds + 1):
        put(table, key)
        table[find(table, key)[0]] = DELETED
    return table


if __name__ == "__main__":
    start = [EMPTY] * 7
    for number in (3, 10, 17):
        put(start, number)
    show("slot", range(7))
    show("put 3, 10, 17", start)

    broken = list(start)
    broken[find(broken, 10)[0]] = EMPTY
    show("empty the slot of 10", broken)
    print(f"find 17: {find(broken, 17)}")

    marked = list(start)
    marked[find(marked, 10)[0]] = DELETED
    show("mark the slot of 10", marked)
    print(f"find 17: {find(marked, 17)}")
    print()
    for name, function in (("put 17, too early", put_too_early), ("put 17, correct", put)):
        table = list(marked)
        function(table, 17)
        show(name, table)
    table = list(marked)
    put_too_early(table, 17)
    table[find(table, 17)[0]] = DELETED
    show("too early, delete 17", table)
    print(f"find 17: {find(table, 17)}")
    table = list(marked)
    put(table, 24)
    show("put 24, correct", table)
    print()
    print("1,009 slots, 1 living key: slots looked at for a key that is not there")
    for rounds in (0, 100, 500, 1_008):
        table = churn(1_009, rounds)
        clean = rebuild(table, 1_009)
        print(f"{rounds:>5} deleted keys: {find(table, 2_019)[1]:>5}   after a rebuild: {find(clean, 2_019)[1]}")
    print()
    print("quadratic probing, 7 slots, home slot 3:", [(3 + i * i) % 7 for i in range(7)])
