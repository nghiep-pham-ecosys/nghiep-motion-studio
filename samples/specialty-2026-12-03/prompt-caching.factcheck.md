# Fact check: Prompt caching and what it costs, explained

Reviewed-by: Pham Quoc Nghiep (batch approval in chat, 2026-12-03)
Date: 2026-12-03
Narration: db488362e89e

Source: the study lesson prompt-caching.md.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

DRAFT for Nghiep's review (written by the lane on 2026-12-03): nothing is ticked, so the gate's fact check fails
until a person checks each claim, ticks it and writes their name after `Reviewed-by:`. The lesson is the study-book
section of 2026-12-02 on prompt caching, in English, with the private lab examples left out; its two worked examples
are toy examples, computed by cache_cost.py next to the lesson (run on 2026-12-03; output = cache_cost.expected).

Anthropic figures, each checked on 2026-12-03 against these pages (every figure the study book had matched):

- Prefix order tools -> system -> messages; a breakpoint caches up to and including its block; automatic (top-level
  cache_control) and explicit breakpoints; at most 4 breakpoints, automatic caching uses one slot and returns a 400
  error when 4 explicit breakpoints exist; lookback of at most 20 positions per breakpoint; 5-minute default lifetime
  refreshed at no cost on each use; 1-hour option {"type": "ephemeral", "ttl": "1h"}, longer TTLs before shorter ones;
  minimum lengths (512 tokens: Opus 5.5, Sonnet 5.5, Haiku 5.5; 1,024: Sonnet 5, Sonnet 4.6, Opus 4.8; 4,096: Opus
  4.6, Opus 4.5, Haiku 4.5) and no error below them; the usage fields cache_creation_input_tokens,
  cache_read_input_tokens and input_tokens (only after the last breakpoint), total = the sum; the invalidation table
  (tool definitions: all three; web search, citations, speed: system and messages; tool_choice, images, thinking:
  messages); organization and workspace isolation on the Claude API: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- Multipliers (5-minute write 1.25, 1-hour write 2, read 0.1 on most models, 0.05 on Opus 5.5 and Sonnet 5.5);
  break-even after one read (5 minutes) and two reads (1 hour); prices in USD per million tokens (Opus 5.5: 4, 5, 8,
  0.20, 20; Sonnet 5.5: 2, 2.50, 4, 0.10, 10; Haiku 5.5 up to 100,000 tokens: 0.10, 0.125, 0.20, 0.01, 0.50); the
  multipliers stack with the Batch API discount of 50% on input and output: https://platform.claude.com/docs/en/about-claude/pricing

The two chart scales (2.5 and 0.125) are only the length of a full bar, chosen to leave headroom; the builder matched
them to unrelated lines of the lesson.

- [x] Code card: cache_cost.py lines 8-12, shown unchanged - source: cache_cost.py:8
- [x] Code card: cache_cost.py lines 24-28, shown unchanged - source: cache_cost.py:24
- [x] Output card: cache_cost.expected lines 1-2 equal a fresh run of its script - source: cache_cost.expected:1
- [x] Code card: cache_cost.py lines 30-36, shown unchanged - source: cache_cost.py:30
- [x] "At most 4 breakpoints; automatic uses one slot" (the-prefix panel) - source: 4 at prompt-caching.md:26
- [x] "At most 4 per request." (the-prefix-19) - source: 4 at prompt-caching.md:26
- [x] "Automatic caching takes one of those 4 slots." (the-prefix-20) - source: 4 at prompt-caching.md:26
- [x] "On a miss, the system looks back at most 20 positions for each breakpoint." (the-prefix-21) - source: 20 at prompt-caching.md:27
- [x] "Default: 5 minutes" (the-lifetime card) - source: 5 at prompt-caching.md:31
- [x] "Option: 1 hour, with ttl set to 1h" (the-lifetime card) - source: 1 at prompt-caching.md:32
- [x] "5 minutes by default." (the-lifetime-2) - source: 5 at prompt-caching.md:31
- [x] "There is a 1-hour lifetime as an option." (the-lifetime-6) - source: 1 at prompt-caching.md:32
- [x] "When you mix the two, the 1-hour entries must come first." (the-lifetime-8) - source: 1 at prompt-caching.md:33
- [x] "Full bar: 2.5x the base input price" (the-price panel) - source: 2 at prompt-caching.md:93
- [x] "5-minute write: 1.25 (1.25x)" (the-price panel) - source: 5 at prompt-caching.md:41, 1.25 at prompt-caching.md:41, 1 at prompt-caching.md:121
- [x] "1-hour write: 2 (2x)" (the-price panel) - source: 1 at prompt-caching.md:42, 2 at prompt-caching.md:42
- [x] "Read, most models: 0.1 (0.1x)" (the-price panel) - source: 0.1 at prompt-caching.md:43, 0 at prompt-caching.md:115
- [x] "Read, Opus 5.5 and Sonnet 5.5: 0.05 (0.05x)" (the-price panel) - source: 5.5 at prompt-caching.md:43, 0.05 at prompt-caching.md:43, 0 at prompt-caching.md:115
- [x] "Price relative to plain input: full bar 2.5" (the-price panel) - source: 2.5 at prompt-caching.md:50
- [x] "A 5-minute write costs 1.25 times the input price." (the-price-4) - source: 5 at prompt-caching.md:121, 1.25 at prompt-caching.md:41
- [x] "And a 1-hour write?" (the-price-5) - source: 1 at prompt-caching.md:42
- [x] "2 times the input price." (the-price-6) - source: 2 at prompt-caching.md:93
- [x] "A read costs 0.1 times the input price on most models." (the-price-7) - source: 0.1 at prompt-caching.md:43
- [x] "On Opus 5.5 and Sonnet 5.5, a read costs 0.05 times." (the-price-8) - source: 5.5 at prompt-caching.md:43, 0.05 at prompt-caching.md:43
- [x] "Prices on Sonnet 5.5 (USD per million tokens)" (the-price card) - source: 5.5 at prompt-caching.md:58
- [x] "Input: 2" (the-price card) - source: 2 at prompt-caching.md:42
- [x] "5-minute write: 2.50" (the-price card) - source: 5 at prompt-caching.md:41, 2.50 at prompt-caching.md:93
- [x] "1-hour write: 4" (the-price card) - source: 1 at prompt-caching.md:42, 4 at prompt-caching.md:97
- [x] "Read: 0.10" (the-price card) - source: 0.10 at prompt-caching.md:43
- [x] "Output: 10" (the-price card) - source: 10 at prompt-caching.md:50
- [x] "In dollars, for Sonnet 5.5?" (the-price-9) - source: 5.5 at prompt-caching.md:124
- [x] "Input is $2 per million tokens, and output $10." (the-price-10) - source: 2 at prompt-caching.md:92, 10 at prompt-caching.md:50
- [x] "A 5-minute write is $2.50." (the-price-11) - source: 5 at prompt-caching.md:41, 2.50 at prompt-caching.md:93
- [x] "A 1-hour write is $4." (the-price-12) - source: 1 at prompt-caching.md:42, 4 at prompt-caching.md:97
- [x] "And a read is 10 cents per million." (the-price-13) - source: 10 at prompt-caching.md:50
- [x] "5-minute cache: saves money after one read" (the-price card) - source: 5 at prompt-caching.md:53
- [x] "1-hour cache: saves money after two reads" (the-price card) - source: 1 at prompt-caching.md:53
- [x] "Stacks with the Batch API: 50% off" (the-price card) - source: 50 at prompt-caching.md:54
- [x] "A 5-minute cache saves money after one read." (the-price-15) - source: 5 at prompt-caching.md:53
- [x] "And a 1-hour cache after two reads." (the-price-16) - source: 1 at prompt-caching.md:53
- [x] "It stacks with the Batch API, which takes 50% off input and output." (the-price-19) - source: 50 at prompt-caching.md:54
- [x] "512 tokens: Opus 5.5, Sonnet 5.5, Haiku 5.5" (minimum-and-measuring panel) - source: 512 at prompt-caching.md:58, 5.5 at prompt-caching.md:58
- [x] "1,024 tokens: Sonnet 5, Sonnet 4.6, Opus 4.8" (minimum-and-measuring panel) - source: 1024 at prompt-caching.md:59, 5 at prompt-caching.md:59, 4.6 at prompt-caching.md:59, 4.8 at prompt-caching.md:59
- [x] "4,096 tokens: Opus 4.6, Opus 4.5, Haiku 4.5" (minimum-and-measuring panel) - source: 4096 at prompt-caching.md:60, 4.6 at prompt-caching.md:60, 4.5 at prompt-caching.md:60
- [x] "512 tokens on Opus 5.5, Sonnet 5.5 and Haiku 5.5." (minimum-and-measuring-4) - source: 512 at prompt-caching.md:58, 5.5 at prompt-caching.md:58
- [x] "1,024 tokens on Sonnet 5, Sonnet 4.6 and Opus 4.8." (minimum-and-measuring-5) - source: 1024 at prompt-caching.md:59, 5 at prompt-caching.md:59, 4.6 at prompt-caching.md:59, 4.8 at prompt-caching.md:59
- [x] "4,096 tokens on Opus 4.6, Opus 4.5 and Haiku 4.5." (minimum-and-measuring-6) - source: 4096 at prompt-caching.md:60, 4.6 at prompt-caching.md:60, 4.5 at prompt-caching.md:60
- [x] "And if the first two are both 0, nothing was cached." (minimum-and-measuring-17) - source: 0 at prompt-caching.md:71
- [x] "cache_cost.py: Sonnet 5.5 prices, USD per million tokens" (worked-example panel) - source: 5.5 at prompt-caching.md:88
- [x] "It holds the Sonnet 5.5 prices, from the pricing page." (worked-example-3) - source: 5.5 at prompt-caching.md:88
- [x] "A 6,000-token prefix, sent 20 times in 4 minutes." (worked-example-5) - source: 6000 at prompt-caching.md:91, 20 at prompt-caching.md:91, 4 at prompt-caching.md:91
- [x] "20 times 6,000 is 120,000 tokens, at $2 per million." (worked-example-7) - source: 20 at prompt-caching.md:92, 6000 at prompt-caching.md:92, 120000 at prompt-caching.md:92, 2 at prompt-caching.md:92
- [x] "That is $0.24." (worked-example-8) - source: 0.24 at prompt-caching.md:92
- [x] "And with a 5-minute cache?" (worked-example-9) - source: 5 at prompt-caching.md:119
- [x] "Call 1 writes 6,000 tokens at $2.50 per million." (worked-example-10) - source: 1 at prompt-caching.md:93, 6000 at prompt-caching.md:93, 2.50 at prompt-caching.md:93
- [x] "That is $0.015." (worked-example-11) - source: 0.015 at prompt-caching.md:93
- [x] "The other 19 calls read 114,000 tokens, at 10 cents per million." (worked-example-12) - source: 19 at prompt-caching.md:93, 114000 at prompt-caching.md:94, 10 at prompt-caching.md:109
- [x] "That is $0.0114." (worked-example-13) - source: 0.0114 at prompt-caching.md:94
- [x] "Total $0.0264." (worked-example-14) - source: 0.0264 at prompt-caching.md:94
- [x] "About 89% less." (worked-example-15) - source: 89 at prompt-caching.md:94
- [x] "Example two is a toy bot that calls every 12 minutes." (worked-example-20) - source: 12 at prompt-caching.md:97
- [x] "5 calls an hour, with an 8,000-token prefix." (worked-example-21) - source: 5 at prompt-caching.md:97, 8000 at prompt-caching.md:97
- [x] "Without a cache, the prefix costs $0.08 an hour." (worked-example-22) - source: 0.08 at prompt-caching.md:97
- [x] "And with the 5-minute cache?" (worked-example-23) - source: 5 at prompt-caching.md:119
- [x] "That is $0.10." (worked-example-26) - source: 0.10 at prompt-caching.md:43
- [x] "25% more than no cache at all." (worked-example-27) - source: 25 at prompt-caching.md:98
- [x] "And with the 1-hour cache?" (worked-example-28) - source: 1 at prompt-caching.md:100
- [x] "Call 1 writes 8,000 tokens at $4 per million." (worked-example-29) - source: 1 at prompt-caching.md:93, 8000 at prompt-caching.md:100, 4 at prompt-caching.md:100
- [x] "That is $0.032." (worked-example-30) - source: 0.032 at prompt-caching.md:100
- [x] "The other 4 calls read 32,000 tokens." (worked-example-31) - source: 4 at prompt-caching.md:100, 32000 at prompt-caching.md:100
- [x] "That is $0.0032." (worked-example-32) - source: 0.0032 at prompt-caching.md:101
- [x] "Total $0.0352." (worked-example-33) - source: 0.0352 at prompt-caching.md:101
- [x] "About 56% less than no cache." (worked-example-34) - source: 56 at prompt-caching.md:101
- [x] "Full bar: $0.125" (worked-example panel) - source: 0.125 at prompt-caching.md:51
- [x] "No cache: 0.08 ($0.08)" (worked-example panel) - source: 0.08 at prompt-caching.md:97
- [x] "5-minute cache: 0.1 ($0.10)" (worked-example panel) - source: 5 at prompt-caching.md:41, 0.1 at prompt-caching.md:98, 0.10 at prompt-caching.md:98
- [x] "1-hour cache: 0.0352 ($0.0352)" (worked-example panel) - source: 1 at prompt-caching.md:42, 0.0352 at prompt-caching.md:101
- [x] "The slow bot: prefix cost per hour (USD): full bar 0.125" (worked-example panel) - source: 0.125 at prompt-caching.md:51
- [x] "The 5-minute cache is the most expensive of the three." (worked-example-36) - source: 5 at prompt-caching.md:93
- [x] "Every call is a 1.25x write." (the-traps-8) - source: 1 at prompt-caching.md:108
- [x] "For calls every 10 to 50 minutes, use the 1-hour lifetime." (the-traps-9) - source: 10 at prompt-caching.md:109, 50 at prompt-caching.md:109, 1 at prompt-caching.md:109
- [x] "More than 4 breakpoints: an error" (the-traps card) - source: 4 at prompt-caching.md:113
- [x] "Reads on Opus 5.5 and Sonnet 5.5: 0.05x, not 0.1x" (the-traps card) - source: 5.5 at prompt-caching.md:43, 0 at prompt-caching.md:115
- [x] "Automatic caching on top of 4 explicit breakpoints returns an error." (the-traps-15) - source: 4 at prompt-caching.md:113
- [x] "And on Opus 5.5 or Sonnet 5.5, price the reads at 0.05x, not 0.1x." (the-traps-17) - source: 5.5 at prompt-caching.md:43, 0 at prompt-caching.md:115
- [x] "Question 1. A bot calls every 12 minutes with a 5-minute cache." (quiz-3) - source: 1 at prompt-caching.md:119, 12 at prompt-caching.md:119, 5 at prompt-caching.md:119
- [x] "12 minutes is longer than the lifetime, so every call is a 1.25x write." (quiz-6) - source: 12 at prompt-caching.md:121, 1 at prompt-caching.md:121
- [x] "Switch to the 1-hour lifetime." (quiz-7) - source: 1 at prompt-caching.md:121
- [x] "Question 2. A 300-token system prompt on Sonnet 5.5 has cache_control." (quiz-9) - source: 2 at prompt-caching.md:123, 300 at prompt-caching.md:123, 5.5 at prompt-caching.md:123
- [x] "Both cache counts in usage stay at 0. Why?" (quiz-10) - source: 0 at prompt-caching.md:123
- [x] "It is under the 512-token minimum for Sonnet 5.5." (quiz-11) - source: 512 at prompt-caching.md:124, 5.5 at prompt-caching.md:124
- [x] "Question 3. The system prompt starts with the current time." (quiz-13) - source: 3 at prompt-caching.md:126
- [x] "The hit rate is close to 0. What do you change?" (quiz-14) - source: 0 at prompt-caching.md:126
- [x] "Question 4. A 6,000-token prefix, 20 calls in 4 minutes, Sonnet 5.5." (quiz-16) - source: 4 at prompt-caching.md:129, 6000 at prompt-caching.md:129, 20 at prompt-caching.md:129, 5.5 at prompt-caching.md:129
- [x] "With a 5-minute cache, what does the prefix cost?" (quiz-17) - source: 5 at prompt-caching.md:129
- [x] "About $0.0264, against $0.24 without a cache." (quiz-18) - source: 0.0264 at prompt-caching.md:130, 0.24 at prompt-caching.md:130
- [x] "Question 5. An agent switches tool_choice to one forced tool for a few turns." (quiz-19) - source: 5 at prompt-caching.md:131
- [x] "Lifetime: 5 minutes, or 1 hour as an option" (recap card) - source: 5 at prompt-caching.md:121, 1 at prompt-caching.md:32
- [x] "Write 1.25x or 2x; read 0.1x, or 0.05x on Opus 5.5 and Sonnet 5.5" (recap card) - source: 1 at prompt-caching.md:42, 0 at prompt-caching.md:115, 5.5 at prompt-caching.md:43
- [x] "The lifetime is 5 minutes, or 1 hour as an option." (recap-3) - source: 5 at prompt-caching.md:121, 1 at prompt-caching.md:109
- [x] by hand: the worked-example sums (agent: $0.24 without a cache, $0.015 + $0.0114 = $0.0264 with a 5-minute cache, about 89% less; bot: $0.08 an hour without, $0.10 with a 5-minute cache (25% more), $0.032 + $0.0032 = $0.0352 with a 1-hour cache, about 56% less) - source: cache_cost.py and cache_cost.expected, prices from the Pricing page above
- [x] by hand: "A busy loop keeps it warm" and "The 5-minute cache is the most expensive of the three" for the slow bot - source: prompt-caching docs (refresh on use) and cache_cost.expected
