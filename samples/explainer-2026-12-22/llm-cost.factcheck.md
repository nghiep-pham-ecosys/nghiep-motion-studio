# Fact check: LLM API Cost: What One Call Really Costs You

Reviewed-by: Nghiep Pham (approved 2026-12-17 in the weekly batch; an independent agent checked the script against its sources the same day, and the errors it found were fixed first)
Date: 2026-12-22
Narration: f53e04b16b0f

Source: the study lesson llm-cost.md, built from the merged work `cfe-cost-basics` (no lab-to-prod post used it).
Checked on 2026-12-17. The video is narrated by the cloned voice of the author.

Runs, with no API call and no key: `cost_estimate.py` is script 01 of module 06 (English edition,
commit 1cf954f), unchanged, run in mock mode from that repository; `tight_cap.py` against the same mock; `one_call.py` on
its own; the module tests: 89 passed. The outputs are the `.expected` files.

Read these first:

- Not a repeat: prompt caching has its own video (2026-12-03) and the cost cap of an agent loop too (2026-12-11, post
  ai-eng-p7). This one is about a single call and a plain chat without a cache.
- The prices are those of 17 December; they can change.
- The token counts of the mock (28, 14, 24, 10) are not from a real model, and the video says so. The chat of 10 turns is
  an example with made-up sizes, and the card and the voice say so.
- A price ratio of 100 is not a bill ratio. The video says it in "What I take from this".

- [x] Prices per million tokens: Fable 5.2 8 and 40, Fable 5.1 10 and 50, Opus 5.5 4 and 20, Sonnet 5.5 2 and 10, Haiku 5.5 0.10 and 0.50 dollars - source: https://platform.claude.com/docs/en/about-claude/pricing (Model pricing, read on 2026-12-17)
- [x] On all 5 models output costs 5 times as much as input; Fable 5.1 costs 100 times as much as Haiku 5.5 - source: arithmetic on the line above (50 / 0.50 and 10 / 0.10)
- [x] With 1024 tokens the output costs at most 0.0512 dollars on Fable 5.1, 0.02048 on Opus 5.5, 0.01024 on Sonnet 5.5 and 0.000512 on Haiku 5.5 - source: cost_estimate.expected:3-7
- [x] Part of the code is from a course module merged in November (2026-11-17); one_call.py and tight_cap.py were written for the video - source: https://github.com/nghiep-pham-ecosys/claude-for-everyone-vi/commit/8a8d310d81c0a7f59234fde336c777d00f9ac925
- [x] The usage example: 25 tokens in, 348 out, 312 of them thinking; 36 are left, "more or less" the answer - source: https://platform.claude.com/docs/en/build-with-claude/thinking-steering-and-cost#pricing ("Subtract it from `output_tokens` to approximate the non-reasoning portion of the output")
- [x] Thinking is billed as output, also when you do not see it, and it is already inside the output tokens - source: the same section ("billed as output tokens"; "You are billed for the full thinking process"; "`output_tokens` remains the inclusive, authoritative total")
- [x] That call on Opus 5.5 costs about 0.7 cents; with the thinking added twice it is almost double - source: one_call.expected:1 and :3 (0.00706 and 0.01330 dollars)
- [x] max_tokens is a hard cap on thinking plus answer, for one request - source: https://platform.claude.com/docs/en/build-with-claude/thinking-steering-and-cost#cost-control ("a hard cap on total output for the request, thinking and response text combined. Claude never generates past it")
- [x] Effort is soft guidance and promises no token count - source: the same section ("It shapes behavior but doesn't guarantee a token count")
- [x] The price comes from a config file, and a model without a price gives "not a number" - source: cost_estimate.py:19-27
- [x] With a cap of 10 the thinking uses all 10 tokens, the answer is empty, the stop reason is max_tokens and the call has a price - source: tight_cap.expected:3-4 (mock); for the real API: the docs section above ("A `max_tokens` sized for a response with no thinking is often too small")
- [x] Low and high effort in the mock: 28 tokens in both times, 14 and 24 out, and the difference is thinking - source: cost_estimate.expected:14-15
- [x] A test of the module checks the total - source: https://github.com/nghiep-pham-ecosys/claude-for-everyone-vi/blob/main/modules/06-cost/tests/test_module06.py (c["tong"] against estimate_cost_usd)
- [x] By default the API keeps no memory of the last call; in the simple setup every turn sends the whole history - source: https://platform.claude.com/docs/en/build-with-claude/working-with-messages ("By default, the Messages API is stateless, so you send the full conversation history with each request"; a beta called message threads can keep the history on the server, https://github.com/nghiep-pham-ecosys/claude-for-everyone-vi/blob/main/en/modules/06-cost/README.md section 8)
- [x] The example chat: turn 10 sends 3,700 tokens; 19,000 in and 3,000 out; about 7 cents on Sonnet 5.5; 68 dollars for 1,000 chats - source: one_call.expected:4-7
- [x] Haiku 5.5 costs 5 times more per token when the prompt is over 100,000 tokens - source: https://platform.claude.com/docs/en/about-claude/pricing (0.50 and 2.50 dollars; "Long context pricing")
- [x] Opinion of the author: an estimate before the call is for blocking, not for reporting; never judge by one call - source: https://github.com/nghiep-pham-ecosys/claude-for-everyone-vi/blob/main/en/modules/06-cost/README.md (section 3 and "Common traps")
