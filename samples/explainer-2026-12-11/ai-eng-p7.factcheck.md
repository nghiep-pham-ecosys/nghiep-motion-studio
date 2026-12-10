# Fact check: Lab to Prod: check an agent's cost cap before the call

Reviewed-by: Pham Quoc Nghiep (batch approval in chat, 2026-12-10; claims checked against sources by Claude Code)
Date: 2026-12-11
Narration: e07938187ac3

Source: the lab-to-prod post 2026-12-11-ai-eng-p7 (https://nghiep-pham-ecosys.github.io/lab-to-prod/notes/2026-12-11-ai-eng-p7/) and its merged work.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

DRAFT for Nghiep's review (written by the lane on 2026-12-10; narrated by the owner's clone): nothing is ticked, so
the gate's fact check fails until a person checks each claim, ticks it and writes their name after `Reviewed-by:`.
The post folder is the lab-to-prod copy at 1b1711f (x.md left out). The lines marked "by hand" hold a claim the
number guard cannot see (no number, or a number matched to a line with another meaning).

Checked by the lane on 2026-12-10: `python cost_cap.py` prints exactly `cost_cap.expected`; the Claude pricing page
(https://platform.claude.com/docs/en/about-claude/pricing, fetched 2026-12-10) lists Claude Haiku 5.5 "for prompts
up to 100,000 tokens" at $0.10 / MTok input and $0.50 / MTok output, and "for prompts over 100,000 tokens" at $0.50
and $2.50; claude-for-everyone-vi at e3825e3 has `chay_agent` in modules/08-agents-workflows/python/07_vong_lap_agent.py
with the cap check before `client.create` (`so.usd + tran_mot_loi_goi > tran_usd`, comment: the input is not known
yet, so a lower bound) and the docstring run line `CLAUDE_MOCK=1`; at bafc376, scripts/chay_that.py sums the module
worst cases (output + input) to "khoảng $0,072 cho cả repo" with module 08 at $0,041 and says it is an estimate, not
measured with the real API. The first work entry (a copy of the ledger) says "graded by 31 tests"; the W50 fact check
could not reproduce that count (18 test functions), so the video does not say it. The guard matched some numbers to a
line with the same number in another sense ("08" to the docstring of cost_cap.py; "After call 4" to the 4 calls of
the before-check); the values hold.

- [x] By hand: an agent loop calls the model again and again; each call costs a little money; checked after each call, the call that broke the cap is already paid for - source: post.md (linkedin: "By the time that check fires, the call that broke the cap is already paid for"; facebook: "An AI agent calls the model again and again")
- [x] By hand: "It is tempting" to check after the call (no claim that most people do it) - source: post.md (facebook: "It is tempting to check the total after each call")
- [x] By hand: the check is built into the agents module of the author's Claude course in Vietnamese; the loop is written by hand and runs in mock mode with no API call; the module has an approval step for tools with side effects and a JSON trace - source: post.md ("I built this check into the agents module of my Claude course in Vietnamese"; "The module itself runs in mock mode, with no API call") and work.yaml (cfe-agents-workflows)
- [x] By hand: three stop conditions (stop_reason, a turn limit, a cost cap), the cap checked before each call; the turn limit stops a loop that never finishes - source: post.md ("three stop conditions ... The cost cap is checked before each call, not after") and 07_vong_lap_agent.py at e3825e3 (`chay_agent`)
- [x] By hand: max_tokens caps the output of one call, so the output ceiling of the next call is max_tokens x output price and is known before the call - source: post.md ("The ceiling is max_tokens times the output price"; "max_tokens turns cost into a number you know before the call")
- [x] By hand: the toy turns are made up and no API is called; the input grows because the history is sent again; the output stays at or under max_tokens - source: cost_cap.py lines 3 and 19-20
- [x] By hand: the check after spends the call, adds its cost, then compares; the check before adds the ceiling to the spend so far and stops without making the call - source: cost_cap.py lines 23-31
- [x] By hand: after call 4 the after-check total ($0.003924) was still under the $0.004 cap, so call 5 went ahead; before call 5 the before-check sum ($0.003924 + $0.000512) passed the cap, so call 5 never happened - source: cost_cap.py (cumulative spend 0.00075, 0.001712, 0.002662, 0.003924, 0.005224, worked by hand from TURNS and the prices) and cost_cap.expected
- [x] By hand: in a real agent the one extra call can be the biggest of the run, because the input grows every turn (reasoning, not a measurement) - source: post.md ("the input, which grows every turn as the history goes back in")
- [x] By hand: the check is a lower bound because it leaves the input of the next call out; the request is known before it is sent, so counting its input tokens first would tighten the check - source: post.md ("It is a lower bound ... Counting input tokens first would tighten it") and the W50 fact check (lab-to-prod content/2026-W50/fact-check.md, judge round 1: "the request is known before the call and its tokens can be counted")
- [x] By hand: the course's loop uses the simple check (output ceiling only) - source: 07_vong_lap_agent.py at e3825e3 (`if so.usd + tran_mot_loi_goi > tran_usd`)
- [x] By hand: the course estimate sums each module's worst case (input and output) module by module; it is an estimate from list prices, not measured with real calls, and a worst case, not a typical run - source: work.yaml (cfe-course-cost-estimate) and scripts/chay_that.py at bafc376 (docstring)
- [x] By hand: most modules cost a few thousandths of a dollar (module sums 0.001 to 0.007, except module 08 at 0.041) - source: cost_cap.py lines 41-42
- [x] The work behind the post: cfe-agents-workflows in claude-for-everyone-vi, merged 2026-11-18: A course module on agents and workflows in mock mode: prompt chaining with a gate, routing, parallel runs, orchestrator-workers and evaluator-optimizer, then an agent loop with three stop conditions (stop_reason, a turn limit, a cost cap), an approval step for tools with side effects and a JSON trace, graded by 31 tests. - source: https://github.com/nghiep-pham-ecosys/claude-for-everyone-vi/commit/e3825e3593213e9810fee8fa06bed9eb1772c20d
- [x] The work behind the post: cfe-course-cost-estimate in claude-for-everyone-vi, merged 2026-11-18: A worst-case cost for running every course script against the real API, summed module by module: about $0.072 with Haiku 5.5 and MAX_TOKENS=1024. It is an estimate from list prices, not a measured bill. - source: https://github.com/nghiep-pham-ecosys/claude-for-everyone-vi/commit/bafc37626afdd0bfcb418d0c6e18c335734adfde
- [x] Code card: cost_cap.py lines 15-17, shown unchanged - source: cost_cap.py:15
- [x] Output card: cost_cap.expected lines 1-3 equal a fresh run of its script - source: cost_cap.expected:1
- [x] Code card: cost_cap.py lines 19-20, shown unchanged - source: cost_cap.py:19
- [x] Code card: cost_cap.py lines 23-31, shown unchanged - source: cost_cap.py:23
- [x] Code card: cost_cap.py lines 40-44, shown unchanged - source: cost_cap.py:40
- [x] Output card: cost_cap.expected lines 4-4 equal a fresh run of its script - source: cost_cap.expected:4
- [x] "It is part 7 of my AI Engineering notes." (intro-5) - source: 7 at post.md:49
- [x] "The card is a table, from a toy example with a cap of $0.004." (intro-6) - source: 0.004 at post.md:10
- [x] "Check after each call: 5 calls, $0.005224, over the cap." (intro-7) - source: 5 at post.md:10, 0.005224 at post.md:10
- [x] "Check before each call: 4 calls, $0.003924, under the cap." (intro-8) - source: 4 at post.md:10, 0.003924 at post.md:10
- [x] "The ceiling of one call is 1024 tokens times $0.50 per million." (intro-9) - source: 1024 at post.md:77, 0.50 at post.md:10
- [x] "Claude Haiku 5.5 list prices" (the-ceiling panel) - source: 5.5 at cost_cap.py:4
- [x] "Input: $0.10 per million tokens" (the-ceiling panel) - source: 0.10 at cost_cap.py:4
- [x] "Output: $0.50 per million tokens" (the-ceiling panel) - source: 0.50 at post.md:10
- [x] "For prompts up to 100,000 tokens" (the-ceiling panel) - source: 100000 at post.md:10
- [x] "Above that: $0.50 and $2.50" (the-ceiling panel) - source: 0.50 at cost_cap.py:5, 2.50 at cost_cap.py:5
- [x] "The course uses Claude Haiku 5.5." (the-ceiling-7) - source: 5.5 at post.md:77
- [x] "Its list price is $0.10 per million input tokens." (the-ceiling-8) - source: 0.10 at cost_cap.py:4
- [x] "And $0.50 per million output tokens." (the-ceiling-9) - source: 0.50 at post.md:10
- [x] "Those prices are for prompts up to 100,000 tokens." (the-ceiling-10) - source: 100000 at post.md:10
- [x] "Above that, they rise to $0.50 and $2.50." (the-ceiling-11) - source: 0.50 at cost_cap.py:5, 2.50 at cost_cap.py:5
- [x] "Max tokens is 1024, as in the course's own cost estimate." (the-ceiling-15) - source: 1024 at work.yaml (cfe-course-cost-estimate):5
- [x] "The cap is $0.004 for one agent run." (the-ceiling-16) - source: 0.004 at cost_cap.py:16
- [x] "1024 times $0.50 per million is $0.000512." (the-ceiling-20) - source: 1024 at post.md:32, 0.50 at post.md:10, 0.000512 at post.md:10
- [x] "The input grows, from 3000 to 10500, because the history is sent again." (the-toy-run-5) - source: 3000 at cost_cap.py:20, 10500 at cost_cap.py:20
- [x] "The output stays at or under 1024, the max tokens." (the-toy-run-6) - source: 1024 at post.md:77
- [x] "It made 5 calls, and spent $0.005224." (the-toy-run-18) - source: 5 at post.md:10, 0.005224 at post.md:10
- [x] "After call 4, the total was still under the cap." (the-toy-run-19) - source: 4 at post.md:10
- [x] "So call 5 went ahead, and the total jumped over." (the-toy-run-20) - source: 5 at post.md:10
- [x] "It made 4 calls, and spent $0.003924." (the-toy-run-23) - source: 4 at post.md:10, 0.003924 at post.md:10
- [x] "Before call 5, it added the ceiling to the total." (the-toy-run-24) - source: 5 at post.md:10
- [x] "That sum passed the cap, so call 5 never happened." (the-toy-run-25) - source: 5 at post.md:10
- [x] "It stopped just under $0.004." (the-toy-run-26) - source: 0.004 at cost_cap.expected:3
- [x] "Toy example with made-up token counts and a $0.004 cap" (the-toy-run panel) - source: 0.004 at post.md:10
- [x] "Check after: over: 5 (5)" (the-toy-run panel) - source: 5 at post.md:18
- [x] "Check before: under: 4 (4)" (the-toy-run panel) - source: 4 at post.md:19
- [x] "Calls made in the toy run: full bar 5" (the-toy-run panel) - source: 5 at post.md:79
- [x] "In the toy run, the input of the last turn is 10500 tokens." (a-lower-bound-6) - source: 10500 at cost_cap.py:20
- [x] "Haiku 5.5 with max_tokens 1024" (a-whole-course panel) - source: 5.5 at post.md:32, 1024 at post.md:32
- [x] "Module 08, the agents module, is the big one." (a-whole-course-9) - source: 08 at cost_cap.py:8
- [x] "The worst case for the whole course is about $0.072." (a-whole-course-10) - source: 0.072 at work.yaml (cfe-course-cost-estimate):5
- [x] "The agents module is $0.041 of it, 57 percent." (a-whole-course-11) - source: 0.041 at post.md:41, 57 at cost_cap.expected:4
- [x] "Toy run: after 5 calls over, before 4 calls under" (recap panel) - source: 5 at post.md:10, 4 at post.md:10
- [x] "Whole course: at most about $0.072, an estimate" (recap panel) - source: 0.072 at post.md:81
- [x] "In the toy run, the check after made 5 calls and went over." (recap-4) - source: 5 at post.md:79
- [x] "The check before made 4 calls and stayed under." (recap-5) - source: 4 at post.md:79
- [x] "And for the whole course, the worst case is about $0.072, an estimate." (recap-7) - source: 0.072 at work.yaml (cfe-course-cost-estimate):5
