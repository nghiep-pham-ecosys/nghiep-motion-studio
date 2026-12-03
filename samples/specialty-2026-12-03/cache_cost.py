"""Cost of a repeated prompt prefix with and without prompt caching (toy examples of prompt-caching.md).

Prices: Claude Sonnet 5.5, USD per million tokens, from https://platform.claude.com/docs/en/about-claude/pricing
(checked 2026-12-03). Only the repeated prefix is counted; output and the uncached tail are the same either way.
Run: python3 cache_cost.py (stdlib only, no API call).
"""

PRICE = {"input": 2.00, "write_5m": 2.50, "write_1h": 4.00, "read": 0.10}  # Sonnet 5.5, USD per MTok


def cost(tokens: int, kind: str) -> float:
    return tokens * PRICE[kind] / 1_000_000


def no_cache(prefix: int, calls: int) -> float:
    return cost(prefix * calls, "input")


def cached(prefix: int, calls: int, writes: int, ttl: str) -> float:
    """``writes`` calls write the prefix (the first one, and any after the cache expired); the rest read it."""
    return cost(prefix * writes, f"write_{ttl}") + cost(prefix * (calls - writes), "read")


# 1. An agent loop: a 6,000-token prefix, 20 calls in 4 minutes (inside one 5-minute lifetime).
plain = no_cache(6000, 20)
five = cached(6000, 20, writes=1, ttl="5m")
print(f"agent, no cache:      ${plain:.4f}")
print(f"agent, 5m cache:      ${five:.4f}  ({1 - five / plain:.0%} less)")

# 2. A bot that calls every 12 minutes, 5 calls an hour, with an 8,000-token prefix.
plain = no_cache(8000, 5)
five = cached(8000, 5, writes=5, ttl="5m")  # 12 minutes > 5 minutes: every call writes again
hour = cached(8000, 5, writes=1, ttl="1h")  # each read refreshes the 1-hour lifetime
print(f"bot, no cache:        ${plain:.4f}")
print(f"bot, 5m cache:        ${five:.4f}  ({five / plain - 1:.0%} more)")
print(f"bot, 1h cache:        ${hour:.4f}  ({1 - hour / plain:.0%} less)")
