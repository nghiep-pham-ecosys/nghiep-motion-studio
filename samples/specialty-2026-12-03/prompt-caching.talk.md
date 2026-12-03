<!-- Talk file of the specialty explainer for the study lesson prompt-caching.md (next to this file). -->
<!-- Build: just explainer samples/specialty-2026-12-03/prompt-caching.md --talk samples/specialty-2026-12-03/prompt-caching.talk.md -->
Title: Prompt caching and what it costs, explained
Job: en-2026-12-03-prompt-caching-explainer

## Intro {classroom}
Lan: Hello, and welcome to Study notes explained. I'm Lan.
Minh: And I'm Minh. Today's notes are about building with the Claude API.
Lan: Both of our voices are AI voices, and the pictures are made with AI.
[points Today | The prefix and the breakpoint | How long a cache lives | What a write and a read cost | The minimum length and how to measure it | Two worked examples, the traps and a quiz]
Minh: The topic is prompt caching, and what it costs.
Lan: First, what a cache covers, and how long it lives.
Minh: Then the prices, the minimum length, and how to measure a hit.
Lan: Then two worked examples with real prices.
Minh: And at the end, the traps and a quiz.

## The problem {cafe}
[still]
Lan: Minh, picture an agent loop. What does it send on every turn?
Minh: The tool definitions, the system prompt, and the history so far.
Lan: And most of that is the same as last turn.
Minh: So every turn pays the full input price for the same text again.
Minh: Prompt caching stores that repeated part.
[card The question | Which part of a prompt can be cached? | For how long? | When does caching cost more than not caching?]
Lan: Which part can be cached? For how long?
Minh: And when does caching cost more than not caching?

## The prefix {desk}
[flow The prefix | tools -> system -> messages]
Minh: What exactly gets cached?
Lan: A prefix, in a fixed order. Tools first, then system, then messages.
[card The breakpoint | A cache_control mark on a block | Caches everything from the start up to that block | A hit needs an identical prefix]
Minh: And where does the prefix end?
Lan: At a breakpoint. That is a cache_control mark on a block.
Lan: It caches everything from the start, up to and including that block.
Minh: Does the next call have to match exactly?
Lan: Yes. A hit needs an identical prefix, text and images included.
Minh: So one changed character early on changes everything after it.
[points Two ways to turn it on | **Automatic:** one cache_control field at the top level | **Explicit:** cache_control on the blocks you choose | At most 4 breakpoints; automatic uses one slot]
Minh: How do I turn it on?
Lan: Two ways. Automatic is one cache_control field at the top level.
Lan: The breakpoint goes on the last cacheable block, and moves as the chat grows.
Minh: And explicit?
Lan: You put cache_control on the blocks you choose.
Minh: How many breakpoints can I use?
Lan: At most 4 per request. Automatic caching takes one of those 4 slots.
Lan: On a miss, the system looks back at most 20 positions for each breakpoint.

## The lifetime {classroom}
[card The lifetime | Default: 5 minutes | Each use refreshes it, at no extra cost | Option: 1 hour, with ttl set to 1h]
Minh: How long does a cache entry live?
Lan: 5 minutes by default.
Lan: Each use refreshes it, at no extra cost. A busy loop keeps it warm.
Minh: And if my calls are slower than that?
Lan: There is a 1-hour lifetime as an option.
Lan: You set the ttl to 1h inside cache_control.
Lan: When you mix the two, the 1-hour entries must come first.

## The price {desk}
[chart Price relative to plain input | max 2.5 | 5-minute write = 1.25 (1.25x) | 1-hour write = 2 (2x) | Read, most models = 0.1 (0.1x) | Read, Opus 5.5 and Sonnet 5.5 = 0.05 (0.05x) | note Full bar: 2.5x the base input price | source prompt-caching.md, Pricing docs 2026-12-03]
Minh: Now the money. What does a cache cost?
Lan: It is a multiplier on the base input price of the model.
Lan: A 5-minute write costs 1.25 times the input price.
Minh: And a 1-hour write?
Lan: 2 times the input price.
Lan: A read costs 0.1 times the input price on most models.
Lan: On Opus 5.5 and Sonnet 5.5, a read costs 0.05 times.
[card Prices on Sonnet 5.5 (USD per million tokens) | Input: 2 | 5-minute write: 2.50 | 1-hour write: 4 | Read: 0.10 | Output: 10]
Minh: In dollars, for Sonnet 5.5?
Lan: Input is $2 per million tokens, and output $10.
Lan: A 5-minute write is $2.50. A 1-hour write is $4.
Minh: And a read is 10 cents per million.
[card Break-even | 5-minute cache: saves money after one read | 1-hour cache: saves money after two reads | Stacks with the Batch API: 50% off]
Lan: So when does it pay off?
Minh: A 5-minute cache saves money after one read.
Lan: And a 1-hour cache after two reads.
Minh: Does it stack with other discounts?
Lan: Yes. It stacks with the Batch API, which takes 50% off input and output.

## Minimum and measuring {cafe}
[points The minimum length | **512 tokens:** Opus 5.5, Sonnet 5.5, Haiku 5.5 | **1,024 tokens:** Sonnet 5, Sonnet 4.6, Opus 4.8 | **4,096 tokens:** Opus 4.6, Opus 4.5, Haiku 4.5 | Shorter: no cache, and no error]
Minh: Can I cache a short prompt?
Lan: There is a minimum length. It depends on the model.
Lan: 512 tokens on Opus 5.5, Sonnet 5.5 and Haiku 5.5.
Lan: 1,024 tokens on Sonnet 5, Sonnet 4.6 and Opus 4.8.
Lan: 4,096 tokens on Opus 4.6, Opus 4.5 and Haiku 4.5.
Minh: What happens below the minimum?
Lan: The request runs without caching, and no error comes back.
[points Three counts in usage | **cache_creation_input_tokens:** written to the cache | **cache_read_input_tokens:** read from the cache | **input_tokens:** only the part after the last breakpoint | Total input: the sum of the three]
Lan: Every response has a usage block with three input counts.
Minh: Cache creation input tokens, written to the cache.
Lan: Cache read input tokens, read from the cache.
Minh: And input tokens?
Lan: Only the tokens after the last breakpoint. Not the whole input.
Minh: So the total input is the sum of the three.
Lan: Right. And if the first two are both 0, nothing was cached.

## What breaks the cache {desk}
[points What breaks the cache | **Tool definitions:** tools, system and messages lost | **Web search, citations, speed:** system and messages lost | **tool_choice, images, thinking:** only messages lost]
Minh: What breaks a cache, apart from a changed prefix?
Lan: Change a tool definition, and you lose everything: tools, system and messages.
Lan: Turn web search or citations on or off, and you lose system and messages.
Minh: And tool_choice?
Lan: Changing tool_choice, images or thinking loses only the messages.
Lan: Yes. And caches are never shared between organizations.
Lan: On the Claude API, they are also kept apart per workspace.

## Worked example {classroom}
[code cache_cost.py 8-12 hl 8 | cache_cost.py: Sonnet 5.5 prices, USD per million tokens]
Minh: Let's put numbers on it. The lesson has a small script for the sums.
Lan: It holds the Sonnet 5.5 prices, from the pricing page.
[code cache_cost.py 24-28 hl 24 | cache_cost.py: the agent loop]
Minh: Example one is a toy agent loop.
Lan: A 6,000-token prefix, sent 20 times in 4 minutes.
Minh: Without a cache?
Lan: 20 times 6,000 is 120,000 tokens, at $2 per million. That is $0.24.
Minh: And with a 5-minute cache?
Lan: Call 1 writes 6,000 tokens at $2.50 per million. That is $0.015.
Lan: The other 19 calls read 114,000 tokens, at 10 cents per million.
Minh: That is $0.0114.
Lan: Total $0.0264. About 89% less.
[output cache_cost.expected 1-2 hl 2 | python3 cache_cost.py]
Lan: Now add a new tool half way.
Minh: The tool definitions change, so the whole cache is lost.
Lan: Right. The next call writes it again from the start.
[code cache_cost.py 30-36 hl 32-33 | cache_cost.py: the slow bot]
Minh: Example two is a toy bot that calls every 12 minutes.
Lan: 5 calls an hour, with an 8,000-token prefix.
Lan: Without a cache, the prefix costs $0.08 an hour.
Minh: And with the 5-minute cache?
Lan: The cache has expired before every call. So every call writes.
Minh: That is $0.10. 25% more than no cache at all.
Minh: And with the 1-hour cache?
Lan: Call 1 writes 8,000 tokens at $4 per million. That is $0.032.
Lan: The other 4 calls read 32,000 tokens. That is $0.0032.
Minh: Total $0.0352. About 56% less than no cache.
[chart The slow bot: prefix cost per hour (USD) | max 0.125 | No cache = 0.08 ($0.08) | 5-minute cache = 0.10 ($0.10) | 1-hour cache = 0.0352 ($0.0352) | note Full bar: $0.125 | source cache_cost.expected]
Lan: Here it is as a chart.
Minh: The 5-minute cache is the most expensive of the three.
Lan: Same prefix, same calls. Only the lifetime changed.

## The traps {cafe}
[points The traps | A timestamp at the start of the prompt | A prompt under the minimum | Calls further apart than the lifetime | Reading input_tokens as the whole input | Adding or removing a tool mid-session]
Lan: Trap one: a timestamp at the start of the system prompt.
Minh: The prefix changes on every call, so it never hits.
Lan: Put the parts that change after the breakpoint.
Minh: Trap two: a prompt under the minimum.
Lan: No cache, and no error. Check the cache creation count after the first call.
Minh: Trap three: calls further apart than the lifetime.
Lan: Every call is a 1.25x write. For calls every 10 to 50 minutes, use the 1-hour lifetime.
Minh: Trap four: reading input tokens as the whole input.
Lan: It is only the part after the last breakpoint.
Minh: Trap five: adding or removing a tool mid-session.
Lan: The whole cache is lost. Keep the tool list fixed, and switch tools in your own logic.
[card Three more | More than 4 breakpoints: an error | Another workspace: a cold cache | Reads on Opus 5.5 and Sonnet 5.5: 0.05x, not 0.1x]
Lan: Automatic caching on top of 4 explicit breakpoints returns an error.
Minh: A new workspace on the Claude API starts with a cold cache.
Lan: And on Opus 5.5 or Sonnet 5.5, price the reads at 0.05x, not 0.1x.

## Quiz {exam}
[still]
Lan: Time for a quiz. Answer aloud in the pause.
Lan: Question 1. A bot calls every 12 minutes with a 5-minute cache.
Lan: The bill is higher than with no cache. Why, and what is the fix? [pause 8]
Minh: 12 minutes is longer than the lifetime, so every call is a 1.25x write.
Minh: Switch to the 1-hour lifetime. One 2x write, then cheap reads.
Lan: Question 2. A 300-token system prompt on Sonnet 5.5 has cache_control.
Lan: Both cache counts in usage stay at 0. Why? [pause 8]
Minh: It is under the 512-token minimum for Sonnet 5.5.
Minh: The request runs without caching, and no error is returned.
Lan: Question 3. The system prompt starts with the current time.
Lan: The hit rate is close to 0. What do you change? [pause 8]
Minh: Move the time after the breakpoint, so the prefix stays the same.
Lan: Question 4. A 6,000-token prefix, 20 calls in 4 minutes, Sonnet 5.5.
Lan: With a 5-minute cache, what does the prefix cost? [pause 8]
Minh: About $0.0264, against $0.24 without a cache.
Lan: Question 5. An agent switches tool_choice to one forced tool for a few turns.
Lan: Which part of the cache is lost? [pause 8]
Minh: Only the messages. The tools and the system prompt still hit.

## Recap {classroom}
[card Recap | A hit needs an identical prefix: tools, system, messages | Lifetime: 5 minutes, or 1 hour as an option | Write 1.25x or 2x; read 0.1x, or 0.05x on Opus 5.5 and Sonnet 5.5 | Below the minimum: no cache, no error | Check the cache counts in usage]
Lan: Let's recap.
Minh: A cache hit needs an identical prefix: tools, system, then messages.
Lan: The lifetime is 5 minutes, or 1 hour as an option.
Minh: Writes cost more than plain input. Reads cost much less.
Lan: So caching pays only when the same prefix is read again in time.
Minh: Below the minimum, nothing is cached, and nothing tells you.
Lan: So read the cache counts in usage after the first call.
Minh: Which of your prompts has a timestamp at the top?
Lan: Thanks for watching Study notes explained. See you next time.
Minh: Bye for now.
