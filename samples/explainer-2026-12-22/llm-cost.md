# Lesson 2026-12-22: What one LLM API call costs

The merged work behind this lesson: `cfe-cost-basics` in the lab-to-prod work ledger, module 06 of the course
claude-for-everyone-vi, merged 2026-11-17 (commit 8a8d310), with an English edition since then.
https://github.com/nghiep-pham-ecosys/claude-for-everyone-vi/commit/8a8d310d81c0a7f59234fde336c777d00f9ac925

Prices were read on 17 December (2026-12-17) on https://platform.claude.com/docs/en/about-claude/pricing, in USD per million tokens.
Every other number comes from a run of the files next to this one, or is marked as an example.

## Concept

- A call is billed on tokens: cost = input tokens x input price + output tokens x output price, both per 1,000,000.
- Prices per million tokens (input, output): Fable 5.2 8 and 40, Fable 5.1 10 and 50, Opus 5.5 4 and 20, Sonnet 5.5 2
  and 10, Haiku 5.5 0.10 and 0.50 (prompts up to 100,000 tokens). On all 5, output costs 5 times as much as input.
  Fable 5.1 against Haiku 5.5: 100 times, for input and for output.
- Output tokens include the thinking of the model, also when the thinking text is hidden.
  https://platform.claude.com/docs/en/build-with-claude/thinking-steering-and-cost#pricing
- `max_tokens` is a hard cap on thinking plus answer, so the largest output cost is known before the call:
  max_tokens x output price / 1,000,000. With 1024 tokens: $0.0512 on Fable 5.1 (5.12 cents, about 5), $0.000512 on
  Haiku 5.5 (0.0512 cents, about 0.05 or a twentieth of a cent).
- `effort` is a soft signal: it changes how much the model thinks, and promises no number.

## Worked example

`cost_estimate.py` is script 01 of the module, copied unchanged from the English edition (commit 1cf954f).
`cost_estimate.expected` is its output in mock mode: no API call, no key; the token counts in part 3 are the mock's.
The function names are Vietnamese: `gia` = price, `tran_chi_phi_output` = cap on the output cost, `tach_chi_phi` = split
the cost. Part 3 asks one question with low and with high effort: 28 tokens in both times, 14 and 24 tokens out; only
the thinking differs. Module tests on 2026-12-17: 89 passed.

`one_call.py` was written for this video:

1. The usage numbers of an example in the Claude docs, priced on Opus 5.5: 25 tokens in, 348 out, of which 312 are
   thinking. 348 - 312 = 36. The call costs $0.00706, about 0.7 cents, and 312 of 348 output tokens, about 90 %, are
   thinking. Adding the thinking again gives $0.0133, almost double.
2. A made-up chat on Sonnet 5.5: 10 turns, 100 tokens per question, 300 per answer, no thinking, no cache. Turn 1 sends
   100 tokens, turn 10 sends 3,700. In all 19,000 tokens in and 3,000 out: $0.038 + $0.030 = $0.068, about 7 cents.
   Without the history the input would be 10 x 100 = 1,000 tokens, so the history makes it 19 times larger. 1,000 such
   chats a day cost 68 dollars.

`tight_cap.py` asks the mock the same question twice. With 1024 tokens the answer is there. With 10 tokens the thinking
uses all 10, the stop reason is `max_tokens`, the answer is empty, and the call still has a price.

## Edge cases

- The cap covers the output of one request only. The input comes on top, and each request of a loop has its own cap.
- The estimate here leaves out prompt caching, batch prices and tools with their own fee.
- Haiku 5.5 costs 5 times more for prompts over 100,000 tokens ($0.50 in, $2.50 out).
- Two models do not count the same text as the same number of tokens, and they do not think the same amount. A price
  ratio is not a bill ratio.

## Quiz

1. The usage says 348 output tokens and 312 thinking tokens. How many output tokens do you pay for?
   Answer: 348. The 312 are already inside.
2. You set max_tokens to 1024 on a model with an output price of 10 dollars per million. What is the most that the output
   can cost?
   Answer: 1024 x 10 / 1,000,000 = $0.01024, about 1 cent.
3. Why does turn 10 of a chat cost more input than turn 1?
   Answer: every turn sends the whole history again.
