"""Which server holds a key? Modulo against a hash ring, when a server joins or leaves.

Run: python3 hash_ring.py   (standard library only, a few seconds)

Written for this video. 10,000 made-up keys. SHA-256 gives the same numbers in every run; Python's own hash() of a
text changes from run to run.
"""
from bisect import bisect
from collections import Counter
from hashlib import sha256

KEYS = [f"user-{n}" for n in range(10_000)]


def number(text):
    return int.from_bytes(sha256(text.encode()).digest()[:8], "big")


def modulo(servers):
    """The classic: hash the key, divide by the number of servers, take the remainder."""
    return lambda key: servers[number(key) % len(servers)]


def ring(servers, points=100):
    """Every server gets some points on a circle. A key belongs to the next point."""
    circle = sorted((number(f"{server}/{n}"), server) for server in servers for n in range(points))
    places = [place for place, _ in circle]

    def find(key):
        return circle[bisect(places, number(key)) % len(circle)][1]
    return find


def names(count):
    return [f"s{n}" for n in range(1, count + 1)]


def moves(before, after):
    """(old server, new server) of every key that changes its server."""
    return [(before(key), after(key)) for key in KEYS if before(key) != after(key)]


def load(find):
    return Counter(find(key) for key in KEYS)


if __name__ == "__main__":
    print("4 servers, then 5: keys that move, of 10,000")
    for label, make in (("modulo", modulo), ("ring", ring)):
        moved = moves(make(names(4)), make(names(5)))
        to_old = sum(new != "s5" for _, new in moved)
        print(f"{label:<8}{len(moved):>6}   to another old server {to_old:>5}")
    print()
    print("one more server: keys that move")
    for count in (4, 9, 19, 49):
        shares = [len(moves(make(names(count)), make(names(count + 1)))) / len(KEYS) for make in (modulo, ring)]
        print(f"{count:>2} to {count + 1:<3} modulo {shares[0]:>4.0%}   ring {shares[1]:>4.0%}   1 in {count + 1:<3}{1 / (count + 1):>4.0%}")
    print()
    print("ring, 5 servers, a fair share is 2,000 keys")
    print("points per server   smallest   largest")
    for points in (1, 10, 100, 1000):
        keys = load(ring(names(5), points))
        loads = [keys[name] for name in names(5)]
        print(f"{points:>17}{min(loads):>11}{max(loads):>10}")
    print()
    print("ring, server s3 fails: keys that each other server gets")
    print("points per server" + "".join(f"{name:>7}" for name in ("s1", "s2", "s4", "s5")))
    for points in (1, 100):
        got = Counter(new for _, new in moves(ring(names(5), points), ring(["s1", "s2", "s4", "s5"], points)))
        print(f"{points:>17}" + "".join(f"{got[name]:>7}" for name in ("s1", "s2", "s4", "s5")))
