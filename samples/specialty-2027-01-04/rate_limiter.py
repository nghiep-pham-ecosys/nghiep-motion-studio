"""Four rate limiters with the same rule, 100 requests per minute, against the same made-up traffic.

Run: python3 rate_limiter.py   (standard library only, about a second)

Written for this video. Time is counted in whole milliseconds, so every result is exact. No clock, no network.
"""
from collections import deque

MINUTE = 60_000  # ms


class FixedWindow:
    """One counter per calendar minute."""

    def __init__(self, limit):
        self.limit, self.window, self.count = limit, None, 0

    def allow(self, now):
        window = now // MINUTE
        if window != self.window:
            self.window, self.count = window, 0
        if self.count >= self.limit:
            return False
        self.count += 1
        return True


class SlidingLog:
    """The time of every request that was let through in the last 60 seconds."""

    def __init__(self, limit):
        self.limit, self.times = limit, deque()

    def allow(self, now):
        while self.times and self.times[0] <= now - MINUTE:
            self.times.popleft()
        if len(self.times) >= self.limit:
            return False
        self.times.append(now)
        return True


class SlidingCounter:
    """Two counters: this minute, plus the part of the last minute that is still in view."""

    def __init__(self, limit):
        self.limit, self.window, self.count, self.previous = limit, 0, 0, 0

    def allow(self, now):
        window, into = divmod(now, MINUTE)
        if window != self.window:
            self.previous = self.count if window == self.window + 1 else 0
            self.window, self.count = window, 0
        if self.previous * (MINUTE - into) + self.count * MINUTE >= self.limit * MINUTE:
            return False
        self.count += 1
        return True


class TokenBucket:
    """Up to `size` tokens; `per_minute` new ones drip in; a request takes one."""

    def __init__(self, size, per_minute):
        self.full, self.per_minute = size * MINUTE, per_minute
        self.level, self.last = self.full, 0  # one token is 60,000 units, one unit per ms and token

    def allow(self, now):
        self.level = min(self.full, self.level + (now - self.last) * self.per_minute)
        self.last = now
        if self.level < MINUTE:
            return False
        self.level -= MINUTE
        return True


def limiters():
    return {"fixed window": FixedWindow(100), "sliding log": SlidingLog(100), "sliding counter": SlidingCounter(100),
            "bucket 100, 100/min": TokenBucket(100, 100), "bucket 50, 50/min": TokenBucket(50, 50)}


def busiest_minute(times):
    """The largest number of allowed requests in any 60 seconds, wherever they start."""
    most, start = 0, 0
    for end, now in enumerate(times):
        while times[start] <= now - MINUTE:
            start += 1
        most = max(most, end - start + 1)
    return most


def burst(second, count=100):
    """`count` requests, spread evenly over one second."""
    return [second * 1000 + k * 1000 // count for k in range(count)]


TRAFFIC = {
    "edge": burst(59) + burst(60),  # the last second of one minute, the first second of the next
    "greedy": list(range(0, 5 * MINUTE, 100)),  # 10 requests a second for 5 minutes
    "half": burst(59) + burst(90),  # the second burst comes in the middle of the next minute
}


def read_then_write(servers, count=99, limit=100):
    """Every server reads the shared counter before any of them writes it back."""
    seen = [count for _ in range(servers)]
    return sum(value < limit for value in seen)


def add_then_check(servers, count=99, limit=100):
    """Every server adds 1 in one atomic step and looks at the number that comes back."""
    allowed = 0
    for _ in range(servers):
        count += 1
        allowed += count <= limit
    return allowed


if __name__ == "__main__":
    print(f"{'busiest 60 seconds':<22}" + "".join(f"{name:>8}" for name in TRAFFIC))
    for name in limiters():
        cells = []
        for times in TRAFFIC.values():
            limiter = limiters()[name]
            cells.append(busiest_minute([now for now in times if limiter.allow(now)]))
        print(f"{name:<22}" + "".join(f"{cell:>8}" for cell in cells))
    print()
    print("greedy: 3,000 requests in 5 minutes, allowed in total")
    for name, limiter in limiters().items():
        print(f"{name:<22}{sum(limiter.allow(now) for now in TRAFFIC['greedy']):>8}")
    print()
    print("100 requests at 0:00 and 100 at 1:06, allowed from the second burst")
    for name, limiter in limiters().items():
        answers = [limiter.allow(now) for now in burst(0) + burst(66)]
        print(f"{name:<22}{sum(answers[100:]):>8}")
    print()
    print("5 servers share one counter, it stands at 99, limit 100")
    print(f"{'read, then write':<22}{read_then_write(5):>8} allowed")
    print(f"{'add, then check':<22}{add_then_check(5):>8} allowed")
