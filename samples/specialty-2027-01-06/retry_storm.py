"""A database stops for 10 seconds. Which retry rule lets the app come back? A small model with made-up traffic.

Run: python3 retry_storm.py   (Python 3.12, standard library only, a few seconds)

Written for this video. One step is 1 millisecond. No network and no clock. The only random part is the jitter, with a fixed seed.
"""
import random
from collections import deque

SECOND = 1000  # ms
START, END = 20 * SECOND, 320 * SECOND  # the database is back at second 20, and we watch for 5 more minutes
TIMEOUT = 1 * SECOND  # a client waits this long for an answer
TRIES = 3


def at_once(retry, rng):
    return 0


def backoff(retry, rng):
    return 1 * SECOND * 2 ** (retry - 1)  # 1 s, then 2 s


def jitter(retry, rng):
    return rng.randrange(backoff(retry, rng) + 1)  # anywhere between 0 and the backoff


def simulate(wait=None, budget=False, skip_dead=False, load=800, stop=10):
    """`load` new requests a second, a server for 1,000. Returns the good answers and the calls of each second."""
    rng, queue, retries, checks = random.Random(6), deque(), {}, {}
    good, calls, tokens = [0] * (END // SECOND), [0] * (END // SECOND), 1000
    for now in range(END):
        sent = [1] * (now * load % SECOND < load) + retries.pop(now, [])  # new requests, and the retries that are due
        for number in sent:
            request = {"try": number, "sent": now, "answered": False}
            queue.append(request)
            checks.setdefault(now + TIMEOUT, []).append(request)
        calls[now // SECOND] += len(sent)

        if not START - stop * SECOND <= now < START:
            while skip_dead and queue and now - queue[0]["sent"] >= TIMEOUT:
                queue.popleft()  # nobody waits for this one any more
            if queue:
                request = queue.popleft()  # 1 ms of work, even if the client is gone
                if now - request["sent"] < TIMEOUT:
                    request["answered"] = True
                    good[now // SECOND] += 1
                    tokens = min(1000, tokens + 1)

        for request in checks.pop(now, []):
            if request["answered"] or request["try"] == TRIES or wait is None:
                continue
            if budget:
                if tokens < 10:
                    continue  # the budget is empty: give up, and say so
                tokens -= 10
            due = now + 1 + wait(request["try"], rng)
            retries.setdefault(due, []).append(request["try"] + 1)
    return good, calls


def healthy_after(good, load=800):
    """Seconds from the restart until every later second has its good answers again (1 % slack)."""
    bad = [second for second, count in enumerate(good) if count < 0.99 * load]
    after = max(bad) + 1 - START // SECOND
    return "not in 5 min" if after >= (END - START) // SECOND else f"{after} s"


RULES = {
    "one try, no retry": {},
    "3 tries, at once": {"wait": at_once},
    "3 tries, backoff": {"wait": backoff},
    "3 tries, + jitter": {"wait": jitter},
    "+ retry budget": {"wait": jitter, "budget": True},
    "+ skip dead work": {"wait": jitter, "skip_dead": True},
}


def crowd(wait, clients=1000, per_second=100):
    """All clients fail in the same moment. The server takes 100 a second and refuses the rest at once."""
    rng, due, second = random.Random(6), {0: [1] * clients}, 0
    calls = busy = 0
    while due:
        waiting = due.pop(second, [])
        rng.shuffle(waiting)
        calls, busy = calls + len(waiting), busy + bool(waiting)
        for number in waiting[per_second:]:
            due.setdefault(second + 1 + wait(number, rng), []).append(number + 1)
        second += 1
    return calls, second, busy


def capped(number, rng):
    return min(20, 2 ** (number - 1)) - 1  # 1, 2, 4, 8, 16, then 20 seconds


def capped_jitter(number, rng):
    return rng.randrange(min(20, 2 ** (number - 1)))


def click(layers, tries=TRIES):
    """Calls that reach a dead database when every layer tries three times."""
    return 1 if layers == 0 else sum(click(layers - 1, tries) for _ in range(tries))


if __name__ == "__main__":
    print(f"{'rule':<20}{'healthy after':>14}{'calls/s, minute 5':>19}{'good/s, minute 5':>18}")
    for name, rule in RULES.items():
        good, calls = simulate(**rule)
        print(f"{name:<20}{healthy_after(good):>14}{sum(calls[-60:]) // 60:>19,}{sum(good[-60:]) // 60:>18,}")
    print()
    print(f"{'1,000 clients':<20}{'calls':>14}{'last one done':>19}{'server at work':>18}")
    for name, wait in {"backoff": capped, "backoff + jitter": capped_jitter}.items():
        calls, seconds, busy = crowd(wait)
        print(f"{name:<20}{calls:>14,}{f'{seconds} s':>19}{f'{busy} s':>18}")
    print()
    print("3 tries + jitter: how much traffic, and how long a stop?")
    for load, stop in ((300, 10), (400, 10), (800, 1), (800, 2)):
        answer = healthy_after(simulate(jitter, load=load, stop=stop)[0], load)
        print(f"{f'{load}/s, stop of {stop} s':<20}{answer:>14}")
    print()
    print("one click, 3 tries in every layer, a dead database")
    for layers in (1, 2, 3):
        print(f"{f'{layers} layer' + 's' * (layers > 1):<20}{click(layers):>14} calls")
