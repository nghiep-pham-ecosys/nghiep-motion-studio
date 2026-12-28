"""Ten servers, one p99 each. What is the p99 of all requests together?

Written for this video. Offline, Python 3.12, standard library only:  python3 p99.py
The requests are made up. There are no random numbers: each server gets an even spread of values from a log-normal curve.
"""
import math
from bisect import bisect_left
from statistics import NormalDist, mean

HEALTHY, SICK = 40, 400  # the median of one server, in milliseconds
EDGES = [5, 10, 25, 50, 100, 250, 500, 1000, 2500, 5000, 10000]  # the default buckets of a Prometheus histogram, in ms


def server(median, requests, spread=0.5):
    """The response times of one server, from its fastest request to its slowest."""
    z = NormalDist().inv_cdf
    return [median * math.exp(spread * z((i + 0.5) / requests)) for i in range(requests)]


def percentile(times, p):
    """Sort, and take the value at the right place (nearest rank)."""
    ordered = sorted(times)
    return ordered[math.ceil(p / 100 * len(ordered)) - 1]


def together(fleet):
    return [time for times in fleet for time in times]


def count(times, edges):
    """A histogram: how many requests fall into each bucket."""
    buckets = [0] * len(edges)
    for time in times:
        buckets[bisect_left(edges, time)] += 1
    return buckets


def read(buckets, edges, p):
    """The percentile of a histogram: find the bucket, then draw a straight line inside it."""
    rank, seen = p / 100 * sum(buckets), 0
    for i, n in enumerate(buckets):
        if n and seen + n >= rank:
            low = edges[i - 1] if i else 0
            return low, edges[i], low + (edges[i] - low) * (rank - seen) / n
        seen += n


def fine(step=1.1):
    """Buckets that grow by 10 percent each, from 1 ms to more than 10 seconds."""
    return [step**i for i in range(98)]


FLEETS = {
    "all healthy": [server(HEALTHY, 1000)] * 10,
    "one sick, full traffic": [server(HEALTHY, 1000)] * 9 + [server(SICK, 1000)],
    "one sick, 10 requests": [server(HEALTHY, 1000)] * 9 + [server(SICK, 10)],
}

if __name__ == "__main__":
    print(f"{'p99 in milliseconds':<25}{'average':>9}{'weighted':>10}{'highest':>9}{'true':>7}")
    for name, fleet in FLEETS.items():
        each = [percentile(times, 99) for times in fleet]
        total = sum(len(times) for times in fleet)
        weighted = sum(p * len(times) for p, times in zip(each, fleet)) / total
        print(f"{name:<25}{mean(each):>9.0f}{weighted:>10.0f}{max(each):>9.0f}{percentile(together(fleet), 99):>7.0f}")

    print("\nhow slow is the sick server?   average   true")
    for factor in (1, 2, 5, 10, 20):
        fleet = [server(HEALTHY, 1000)] * 9 + [server(HEALTHY * factor, 1000)]
        print(f"{factor:>4} times {mean(percentile(times, 99) for times in fleet):>26.0f}"
              f"{percentile(together(fleet), 99):>7.0f}")

    fleet = FLEETS["one sick, full traffic"]
    truth = percentile(together(fleet), 99)
    slow = [sum(time > truth for time in times) for times in fleet]
    print(f"\nrequests over {truth:.0f} ms: {slow[0]} on each healthy server, {slow[-1]} on the sick one")

    print("\nadd the counts, then read the p99 (one sick, full traffic)")
    for name, edges in (("11 default buckets", EDGES), ("98 fine buckets", fine())):
        added = [sum(column) for column in zip(*(count(times, edges) for times in fleet))]
        low, high, guess = read(added, edges, 99)
        print(f"{name:<20}between {low:>4.0f} and {high:>5.0f}, read as {guess:>4.0f}, true {truth:.0f}")

    print("\none day, minute by minute: 1,380 quiet minutes and 60 busy ones")
    quiet, busy = server(HEALTHY, 100), server(SICK, 5000)
    each = [percentile(quiet, 99)] * 1380 + [percentile(busy, 99)] * 60
    print(f"average of the minutes {mean(each):.0f}, true {percentile(quiet * 1380 + busy * 60, 99):.0f}")

    print("\none page needs many calls; each call is slow 1 time in 100")
    for calls in (1, 10, 50, 100):
        print(f"{calls:>4} calls: {100 * (1 - 0.99**calls):>3.0f} % of the pages wait for a slow one")

    print("\nthe ten lists added up, default buckets (one sick, full traffic)")
    fleet, seen = FLEETS["one sick, full traffic"], 0
    for edge, n in zip(EDGES, count(together(fleet), EDGES)):
        seen += n
        if n:
            print(f"up to {edge:>5} ms: {n:>5} requests, {seen:>6} so far")

    print("\nanother question: which share takes more than 500 ms?")
    shares = [100 * sum(time > 500 for time in times) / len(times) for times in fleet]
    everyone = together(fleet)
    print(f"healthy servers {shares[0]:.1f} %, the sick one {shares[-1]:.1f} %, average {mean(shares):.2f} %")
    print(f"counted over all requests: {100 * sum(time > 500 for time in everyone) / len(everyone):.2f} %")
