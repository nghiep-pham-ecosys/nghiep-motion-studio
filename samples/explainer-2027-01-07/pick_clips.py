"""Pick clips for a set: one search, three memories. The first two forget something that they still need.

Run: python3 pick_clips.py   (standard library only, a few seconds)

Written for this video. A small model of the bug in pull request 148: clips must not overlap, a set has up to 3 clips,
and every different title in the set is worth 100 points. The other points say how good a clip is (at most 30).
"""
import random
from itertools import combinations
from typing import NamedTuple

TITLE = 100


class Clip(NamedTuple):
    start: int
    end: int
    title: str  # "" for a clip without a title
    points: int


def true_score(chain):
    """The rule: each title counts once, wherever it is in the set."""
    return sum(clip.points for clip in chain) + TITLE * len({clip.title for clip in chain if clip.title})


def neighbour_score(chain):
    """The bug: a title counts again when only the clip just before it has another one."""
    before = ("",) + tuple(clip.title for clip in chain)
    return sum(clip.points + TITLE * (clip.title not in ("", old)) for clip, old in zip(chain, before))


def last_clip(chain):
    return chain[-1]


def last_clip_and_titles(chain):
    return chain[-1], frozenset(clip.title for clip in chain if clip.title)


def search(clips, count, score, memory):
    """Grow the chains clip by clip. Of all chains with the same memory, only the best one stays."""
    best = {memory((clip,)): (clip,) for clip in clips}
    for _ in range(count - 1):
        longer = {}
        for chain in best.values():
            for clip in clips:
                if clip.start >= chain[-1].end:
                    new = chain + (clip,)
                    key = memory(new)
                    if key not in longer or score(new) > score(longer[key]):
                        longer[key] = new
        best = longer or best  # more clips come first, as in the real code
    return max(best.values(), key=score), len(best)


def try_all(clips, count):
    """No memory, no trick: look at every set, and take the best of the longest ones."""
    for size in range(count, 0, -1):
        sets = [chain for chain in combinations(sorted(clips, key=lambda clip: clip.start), size)
                if all(a.end <= b.start for a, b in zip(chain, chain[1:]))]
        if sets:
            return max(sets, key=true_score)


SEARCHES = {
    "neighbour": (neighbour_score, last_clip),
    "whole chain": (true_score, last_clip),
    "with titles": (true_score, last_clip_and_titles),
}
FIRST = [Clip(0, 50, "A", 30), Clip(50, 100, "", 20), Clip(100, 150, "A", 30), Clip(103, 150, "C", 10)]
SECOND = [Clip(0, 50, "A", 30), Clip(3, 50, "B", 10), Clip(50, 100, "", 20), Clip(100, 150, "A", 30)]


def show(chain):
    return " ".join(clip.title or "-" for clip in chain)


def random_clips(rng):
    clips = []
    for _ in range(rng.randint(4, 10)):
        start = rng.randint(0, 9)
        clips.append(Clip(start, start + rng.randint(2, 4), rng.choice(("", "A", "B", "C")), rng.randint(1, 30)))
    return clips


if __name__ == "__main__":
    for name, clips in (("first", FIRST), ("second", SECOND)):
        print(f"{name} timeline     set      it thinks   it is worth")
        for label, (score, memory) in SEARCHES.items():
            chain, _ = search(clips, 3, score, memory)
            print(f"{label:<18}{show(chain):<12}{score(chain):>6}{true_score(chain):>14}")
        chain = try_all(clips, 3)
        print(f"{'try all':<18}{show(chain):<12}{true_score(chain):>6}{true_score(chain):>14}")
        print()
    print("2000 random timelines: sets that are not the best")
    print("seed   " + "".join(f"{label:>13}" for label in SEARCHES))
    for seed in range(1, 6):
        rng, wrong = random.Random(seed), dict.fromkeys(SEARCHES, 0)
        for _ in range(2000):
            clips = random_clips(rng)
            goal = true_score(try_all(clips, 3))
            for label, (score, memory) in SEARCHES.items():
                wrong[label] += true_score(search(clips, 3, score, memory)[0]) < goal
        print(f"{seed:<7}" + "".join(f"{count:>13}" for count in wrong.values()))
    print()
    print("6 clips, every title comes back 7 times: chains to remember")
    print("titles " + "".join(f"{label:>13}" for label in SEARCHES))
    for titles in (2, 4, 6, 8, 10):
        clips = [Clip(n, n + 1, f"T{n % titles}", 10) for n in range(7 * titles)]
        print(f"{titles:<7}" + "".join(f"{search(clips, 6, *how)[1]:>13,}" for how in SEARCHES.values()))
