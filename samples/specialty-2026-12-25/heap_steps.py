"""How many swaps does it take to build a heap? Two ways, counted on the same numbers.

Run: python3 heap_steps.py   (standard library only, about 5 seconds)

A small max-heap in a Python list, written for this note. Children of position p: 2p + 1 and 2p + 2.
"""
import random


def sink(a, p):
    """Move a[p] down to its place; return the number of swaps."""
    swaps = 0
    while (child := 2 * p + 1) < len(a):
        if child + 1 < len(a) and a[child + 1] > a[child]:
            child += 1
        if a[p] >= a[child]:
            break
        a[p], a[child] = a[child], a[p]
        p, swaps = child, swaps + 1
    return swaps


def rise(a, p):
    """Move a[p] up to its place; return the number of swaps."""
    swaps = 0
    while p and a[p] > a[(p - 1) // 2]:
        a[p], a[(p - 1) // 2] = a[(p - 1) // 2], a[p]
        p, swaps = (p - 1) // 2, swaps + 1
    return swaps


def build_from_the_bottom(values):
    a = list(values)
    return a, sum(sink(a, p) for p in range(len(a) // 2 - 1, -1, -1))


def build_by_adding(values):
    a, swaps = [], 0
    for value in values:
        a.append(value)
        swaps += rise(a, len(a) - 1)
    return a, swaps


def is_heap(a):
    return all(a[(p - 1) // 2] >= a[p] for p in range(1, len(a)))


def levels(n):
    """(nodes on the level, most swaps one of them can need) for a full tree of n nodes, top level first."""
    height = n.bit_length() - 1
    return [(2 ** d, height - d) for d in range(height + 1)]


if __name__ == "__main__":
    print("level  nodes  most swaps down  nodes x swaps")
    for depth, (nodes, down) in enumerate(levels(15)):
        print(f"{depth:>5}  {nodes:>5}  {down:>15}  {nodes * down:>13}")
    print(f"total for 15 nodes: {sum(n * d for n, d in levels(15))}")
    print()
    print("input           n   from the bottom  per item  one by one  per item")
    for n in (1_023, 1_048_575):
        shuffled = random.Random(7).sample(range(n), n)
        for name, values in (("rising", range(n)), ("random", shuffled)):
            (one, down), (two, up) = build_from_the_bottom(values), build_by_adding(values)
            assert is_heap(one) and is_heap(two)
            print(f"{name}  {n:>9,}   {down:>15,}  {down / n:>8.2f}  {up:>10,}  {up / n:>8.2f}")
    print()
    a = list(range(1, 8))
    print(f"{'the list':<24}{a}")
    for p in (2, 1, 0):
        item = a[p]
        swaps = sink(a, p)
        text = f"sink the {item}: {swaps} swap{'s' if swaps > 1 else ''}"
        print(f"{text:<24}{a}")
