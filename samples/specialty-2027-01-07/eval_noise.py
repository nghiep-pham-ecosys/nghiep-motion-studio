"""Is a better eval score a better prompt? Exact chances for a test with right and wrong answers, no random numbers.

Run: python3 eval_noise.py   (standard library only, about a second)

Written for this video. No model is called. A case is right with a fixed chance, and the cases don't influence each other.
"""
from math import comb, sqrt


def spread(chances):
    """The chance of each number of right answers, when case i is right with chances[i]."""
    table = [1.0]
    for p in chances:
        table = [a * (1 - p) + b * p for a, b in zip(table + [0.0], [0.0] + table)]
    return table


def looks_better(chances, points):
    """The same prompt runs twice. The chance that run 2 is ahead by at least so many percentage points."""
    table, lead = spread(chances), points * len(chances) // 100
    return sum(first * sum(table[right + lead:]) for right, first in enumerate(table))


def plausible(right, cases, z=1.96):
    """The 95 % Wilson interval: the true rates that fit this score."""
    p, n = right / cases, cases
    middle, half = p + z * z / (2 * n), z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (middle - half) / (1 + z * z / n), (middle + half) / (1 + z * z / n)


def best_of(tries, chances):
    """The average score of the best of several equal prompts."""
    table, total, below = spread(chances), 0.0, 0.0
    for right, chance in enumerate(table):
        total += right / len(chances) * ((below + chance) ** tries - below ** tries)
        below += chance
    return total


def coin(fixed, broken):
    """If a changed case is fixed or broken by a fair coin: the chance of a result at least this one-sided."""
    n = fixed + broken
    return min(1.0, 2 * sum(comb(n, k) for k in range(max(fixed, broken), n + 1)) / 2 ** n)


def seen(cases, fixes, breaks):
    """The new prompt really fixes and breaks these shares of all cases. The chance that the coin test says so."""
    total = 0.0
    for changed, chance in enumerate(spread([fixes + breaks] * cases)):
        if chance > 1e-9:
            for fixed, share in enumerate(spread([fixes / (fixes + breaks)] * changed)):
                if 2 * fixed > changed and coin(fixed, changed - fixed) < 0.05:
                    total += chance * share
    return total


if __name__ == "__main__":
    print("the same prompt, run twice: the second run looks 4 points better")
    print("cases   chance")
    for cases in (50, 100, 200, 500, 1000, 2000):
        print(f"{cases:>5}{looks_better([0.82] * cases, 4):>9.1%}")
    print()
    print("50 cases, other prompts")
    for label, chances in (("right 50 % of the time", [0.5] * 50), ("right 70 % of the time", [0.7] * 50),
                           ("right 90 % of the time", [0.9] * 50),
                           ("30 easy cases, 20 hard", [0.98] * 30 + [0.58] * 20),
                           ("40 always right, 10 rarely", [1.0] * 40 + [0.1] * 10)):
        print(f"{label:<28}{looks_better(chances, 4):>7.1%}")
    print()
    print("a score of 86 %: the true rate can be")
    for cases in (50, 200, 1000):
        low, high = plausible(cases * 86 // 100, cases)
        print(f"{cases:>5} cases   {low:.0%} to {high:.0%}")
    print()
    print("equal prompts at 82 %, 50 cases: the best score, on average")
    for tries in (1, 3, 10, 20):
        print(f"best of {tries:<3}{best_of(tries, [0.82] * 50):>6.1%}")
    print(f"best of 10, with 30 easy cases and 20 hard{best_of(10, [0.98] * 30 + [0.58] * 20):>6.1%}")
    print()
    print("fixed  broken   as one-sided by a coin")
    for fixed, broken in ((2, 0), (9, 7), (5, 0), (6, 0), (7, 1), (8, 1), (9, 2), (10, 2)):
        print(f"{fixed:>5}{broken:>8}{coin(fixed, broken):>12.1%}")
    print()
    print("really 4 points better: how often fixed and broken show it")
    print("cases   8 % fixed, 4 % broken   4 % fixed, 0 % broken")
    for cases in (50, 200, 500, 1000):
        print(f"{cases:>5}{seen(cases, 0.08, 0.04):>24.0%}{seen(cases, 0.04, 0.0):>24.0%}")
