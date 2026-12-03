# Lesson 2026-12-03: Prompt caching and what it costs

Track: building with the Claude API, cost and latency.

The question of the lesson: **which part of a prompt can be cached, for how long, and when does caching cost more
than not caching?** An agent loop or a chatbot sends the same prefix on every turn: the tool definitions, the system
prompt and the history. Without a cache, every turn pays the full input price for the repeated part, and waits for it.

Every price, lifetime, minimum length and multiplier below was checked on 2026-12-03 against:

- Prompt caching: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- Pricing: https://platform.claude.com/docs/en/about-claude/pricing

## Concept

### The prefix and the breakpoint

- The cache covers a **prefix** in a fixed order: `tools`, then `system`, then `messages`.
- A **breakpoint** is a `cache_control` mark on a block. It caches everything from the start up to and including
  that block.
- A cache hit needs an **identical** prefix, text and images included. One changed character early on changes
  everything after it.
- Two ways to turn it on. **Automatic:** one `cache_control` field at the top level of the request; the breakpoint
  goes on the last cacheable block and moves forward as the conversation grows. **Explicit:** `cache_control` on the
  blocks you choose.
- At most **4 breakpoints** per request; automatic caching uses one of the 4 slots. On a miss, the system looks
  back at most **20 positions** for each breakpoint, counting the breakpoint itself.

### The lifetime

- The default lifetime is **5 minutes**. Each use refreshes it at no extra cost.
- A **1-hour** lifetime is an option: `{"type": "ephemeral", "ttl": "1h"}`.
- When both are used, the 1-hour entries must come before the 5-minute ones.

### The price

Relative to the base input price of the model:

| Operation | Times the base input price |
| --- | --- |
| Cache write, 5-minute lifetime | 1.25 |
| Cache write, 1-hour lifetime | 2 |
| Cache read (hit) | 0.1 on most models; 0.05 on Opus 5.5 and Sonnet 5.5 |

Prices in USD per million tokens:

| Model | Input | 5m write | 1h write | Read | Output |
| --- | --- | --- | --- | --- | --- |
| Claude Opus 5.5 | 4 | 5 | 8 | 0.20 | 20 |
| Claude Sonnet 5.5 | 2 | 2.50 | 4 | 0.10 | 10 |
| Claude Haiku 5.5, prompts up to 100,000 tokens | 0.10 | 0.125 | 0.20 | 0.01 | 0.50 |

- **Break-even:** a 5-minute cache saves money after one read; a 1-hour cache after two reads.
- The cache multipliers stack with the Batch API discount (50% off input and output).

### The minimum length

- **512 tokens** on Opus 5.5, Sonnet 5.5 and Haiku 5.5.
- **1,024 tokens** on Sonnet 5, Sonnet 4.6 and Opus 4.8.
- **4,096 tokens** on Opus 4.6, Opus 4.5 and Haiku 4.5.
- A shorter prefix is processed **without caching, and no error is returned**.

### Measuring it

The `usage` block of every response has three input counts:

- `cache_creation_input_tokens`: tokens written to the cache by this request;
- `cache_read_input_tokens`: tokens read from the cache;
- `input_tokens`: only the tokens **after the last breakpoint**, not the whole input.

Total input is the sum of the three. If the first two are both 0, nothing was cached.

### What breaks the cache

| What changes | Tools | System | Messages |
| --- | --- | --- | --- |
| Tool definitions | lost | lost | lost |
| Web search or citations on or off, speed setting | kept | lost | lost |
| `tool_choice`, images added or removed, thinking parameters | kept | kept | lost |

Caches are never shared between organizations. On the Claude API they are also kept apart per workspace.

*In one line:* a cache hit needs an identical prefix. Writes cost more than plain input and reads cost much less, so
caching pays only when the same prefix is read again before its lifetime ends.

## Worked example

Two toy examples on Claude Sonnet 5.5. Only the repeated prefix is counted; the script `cache_cost.py` next to this
lesson does the sums (its output is in `cache_cost.expected`).

1. An agent loop sends a 6,000-token prefix (tool schemas and the system prompt) 20 times in 4 minutes.
   Without a cache: 20 x 6,000 = 120,000 tokens x $2 per million = **$0.24**.
2. With a 5-minute cache, call 1 writes 6,000 tokens at $2.50 per million: $0.015. The other 19 calls read
   114,000 tokens at $0.10 per million: $0.0114. Total **$0.0264**, about **89%** less.
3. If a new tool is added half way, the tool definitions change. The whole cache is lost, and the next call writes
   it again from the start.
4. A bot calls every 12 minutes, 5 calls an hour, with an 8,000-token prefix. Without a cache: **$0.08** an hour.
5. With a 5-minute cache, the cache has expired before every call, so every call writes: **$0.10**, 25% more than no
   cache at all.
6. With a 1-hour cache, call 1 writes 8,000 tokens at $4 per million: $0.032. The other 4 calls read 32,000 tokens
   at $0.10 per million: $0.0032. Total **$0.0352**, about 56% less than no cache.

## Edge cases

- **A timestamp at the start of the system prompt.** The prefix changes on every call, so it never hits. Put the
  parts that change after the breakpoint.
- **A prompt under the minimum.** No cache and no error. Check `cache_creation_input_tokens` after the first call.
- **Calls further apart than the lifetime.** Every call is a 1.25x write, which costs more than no cache. For calls
  every 10 to 50 minutes, use the 1-hour lifetime.
- **Reading `input_tokens` as the whole input.** It is only the part after the last breakpoint.
- **Adding or removing a tool mid-session.** The whole cache is lost. Keep the tool list fixed, and switch tools on
  and off in your own logic, not in the definitions.
- **More than 4 breakpoints.** Automatic caching on top of 4 explicit breakpoints returns an error.
- **Another workspace.** On the Claude API the cache is per workspace, so it starts cold.
- **Pricing reads at 0.1x on Opus 5.5 or Sonnet 5.5.** Those two models read at 0.05x.

## Quiz

1. A bot calls the API every 12 minutes with an 8,000-token system prompt and a 5-minute cache. The bill is higher
   than with no cache. Why, and what is the fix?
   Answer: 12 minutes is longer than the 5-minute lifetime, so every call is a 1.25x write. Switch to the 1-hour
   lifetime: one 2x write, then cheap reads, and each read refreshes the hour.
2. A 300-token system prompt on Sonnet 5.5 has `cache_control`, but both cache counts in `usage` stay at 0. Why?
   Answer: it is under the 512-token minimum for Sonnet 5.5. The request runs without caching, and no error is
   returned.
3. The system prompt starts with the current time, and the hit rate is close to 0. What do you change?
   Answer: move the time after the breakpoint, to the end of the prompt or into the user message, so the prefix
   stays the same.
4. A 6,000-token prefix, 20 calls in 4 minutes, Sonnet 5.5, a 5-minute cache. What does the prefix cost?
   Answer: about $0.0264: one write of $0.015 and 19 reads of $0.0114, against $0.24 without a cache.
5. An agent switches `tool_choice` from auto to one forced tool for a few turns. Which part of the cache is lost?
   Answer: only the messages. The tools and the system prompt still hit. Changing a tool definition would lose all
   three.
