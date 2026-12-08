# Fact check: Lab to Prod: a tool schema checks the range, not the unit

Reviewed-by: Pham Quoc Nghiep (batch approval in chat, 2026-12-08)
Date: 2026-12-08
Narration: 054001ccb915

Source: the lab-to-prod post 2026-12-08-ai-eng-p5 (https://nghiep-pham-ecosys.github.io/lab-to-prod/notes/2026-12-08-ai-eng-p5/) and its merged work.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

DRAFT for Nghiep's review (written by the lane on 2026-12-08): nothing is ticked, so the gate's fact check fails
until a person checks each claim, ticks it and writes their name after `Reviewed-by:`. The post folder is the
lab-to-prod copy at 1b1711f; schemas.py is src/process_sim_lab/agent/schemas.py of process-sim-lab at the merge
commit of PR #20 (886a0f7); runner.py, evaluate.py and 01-cstr-first-order.json are src/process_sim_lab/agent/runner.py,
src/process_sim_lab/agent/evaluate.py and evals/cases/01-cstr-first-order.json at the merge commit of PR #22 (f3bf178).
`python unit_slip.py` was run on 2026-12-08 and its output equals unit_slip.expected. The lines marked "by hand" hold
a number the guard matched to a line with another meaning, or a claim without a number.

Checked on 2026-12-08: the post folder equals lab-to-prod 1b1711f (post.md also equals origin/main); schemas.py equals
process-sim-lab 886a0f7 and runner.py, evaluate.py and 01-cstr-first-order.json equal f3bf178 (byte compare); PR #20 and
PR #22 are merged (2026-11-18, merge commits 886a0f7 and f3bf178), and src/process_sim_lab/agent/ did not exist before
PR #20; TOOL_SCHEMAS holds 9 tools, each with one example input, and every number property states its unit (or
"dimensionless"); a fresh `python unit_slip.py` equals unit_slip.expected; the library's own run_tool gives
"$.volume: must be > 0, got -2.0" for volume -2 and accepts flow 4.0 with X = 0.00498; `python -m
process_sim_lab.agent.evaluate` at f3bf178 prints "10/10 cases passed" with no LLM call, and every case has a source
and an abs_tol; every code and output card in scenes.json equals its file lines. Some guard sources point at a line
with the same number in another sense (V = 2 m3 is at post.md:30 and unit_slip.py:5, not post.md:10 or 54;
0.0050 is at post.md:10, 20 and 34, not post.md:56); the values hold.

- [x] The work behind the post: psl-tool-schemas in process-sim-lab, merged 2026-11-18: One JSON Schema per operation (9 tools, an SI unit on every property, an example input taken from the hand-checked tests) and a small stdlib validator whose errors name the field path, such as "$.volume: must be > 0". - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/20
- [x] The work behind the post: psl-tool-runner-evals in process-sim-lab, merged 2026-11-18: A tool runner that validates a call, runs the operation and returns plain JSON or a typed error (unknown tool, invalid input, model error, convergence error), plus 10 fixed evaluation cases, each tied to its source test and tolerance: 10/10 pass, with no LLM call. - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/22
- [x] Code card: schemas.py lines 1-5, shown unchanged - source: schemas.py:1
- [x] Code card: schemas.py lines 243-253, shown unchanged - source: schemas.py:243
- [x] Code card: unit_slip.py lines 35-38, shown unchanged - source: unit_slip.py:35
- [x] Code card: unit_slip.py lines 41-45, shown unchanged - source: unit_slip.py:41
- [x] Code card: unit_slip.py lines 28-31, shown unchanged - source: unit_slip.py:28
- [x] Output card: unit_slip.expected lines 1-3 equal a fresh run of its script - source: unit_slip.expected:1
- [x] Code card: schemas.py lines 247-249, shown unchanged - source: schemas.py:247
- [x] Code card: runner.py lines 9-19, shown unchanged - source: runner.py:9
- [x] Code card: 01-cstr-first-order.json lines 1-16, shown unchanged - source: 01-cstr-first-order.json:1
- [x] Code card: evaluate.py lines 20-23, shown unchanged - source: evaluate.py:20
- [x] "It is part 5 of the AI Engineering notes." (intro-7) - source: 5 at post.md:48
- [x] "9 tools in all." (the-work-5) - source: 9 at post.md:28
- [x] "The second pull request added a runner and 10 evaluation cases." (the-work-10) - source: 10 at post.md:40
- [x] "The conversion X is that number over 1 plus that number." (the-reactor-tool-15) - source: 1 at schemas.py:467
- [x] "With k 0.01, V 2 and Q 0.004, tau is 500 seconds." (the-reactor-tool-16) - source: 0.01 at post.md:76, 2 at post.md:54, 0.004 at post.md:76, 500 at unit_slip.py:5
- [x] "And X is 0.8333." (the-reactor-tool-17) - source: 0.8333 at post.md:76
- [x] "The first has the right units: Q is 0.004 cubic metres per second." (three-calls-2) - source: 0.004 at post.md:10
- [x] "The second has a volume of -2." (three-calls-3) - source: 2 at post.md:10
- [x] "And the third types the flow as 4. Someone meant litres per second." (three-calls-4) - source: 4 at post.md:10
- [x] "Right units: accepted, X is 0.8333." (three-calls-10) - source: 0.8333 at unit_slip.expected:1
- [x] "And the flow typed as 4?" (three-calls-14) - source: 4 at post.md:10
- [x] "X is 0.0050." (three-calls-16) - source: 0.0050 at post.md:10
- [x] "4 is a valid positive number." (three-calls-18) - source: 4 at post.md:36
- [x] "The schema cannot know that it meant 0.004 cubic metres per second." (three-calls-20) - source: 0.004 at post.md:36
- [x] "Toy CSTR call, k = 0.01 1/s, V = 2 m3" (the-silent-error panel) - source: 0.01 at post.md:30, 1 at post.md:30, 2 at post.md:10
- [x] "Q in m3/s: 0.8333 (0.8333)" (the-silent-error panel) - source: 0.8333 at post.md:10
- [x] "Q typed in L/s: 0.005 (0.0050)" (the-silent-error panel) - source: 0.005 at post.md:10, 0.0050 at post.md:10
- [x] "Conversion X of the same reactor: full bar 1" (the-silent-error panel) - source: 1 at evaluate.py:22
- [x] "The conversion drops from 0.83 to 0.005." (the-silent-error-3) - source: 0.83 at post.md:36, 0.005 at post.md:36
- [x] "The answer is wrong by more than 100 times." (the-silent-error-4) - source: 100 at post.md:64
- [x] "The example call shows a flow of 0.004, not 4." (the-unit-in-the-descript-9) - source: 0.004 at post.md:10, 4 at post.md:10
- [x] "evals/cases/01-cstr-first-order.json" (the-runner-and-the-cases panel) - source: 01 at unit_slip.py:4
- [x] "10 fixed tool calls." (the-runner-and-the-cases-10) - source: 10 at post.md:40
- [x] "10 out of 10 pass, with no LLM call at all." (the-runner-and-the-cases-17) - source: 10 at post.md:40
- [x] "And the 10 cases test the tools, not the agent." (the-limits-7) - source: 10 at post.md:40
- [x] "The validator rejects volume -2 and names the field" (recap card) - source: 2 at post.md:28
- [x] "Flow typed as 4 L/s passes: X drops from 0.8333 to 0.0050" (recap card) - source: 4 at post.md:56, 0.8333 at post.md:10, 0.0050 at post.md:56
- [x] "10 evaluation cases pass with no LLM call" (recap card) - source: 10 at post.md:40
- [x] "The validator rejected a volume of -2, and named the field." (recap-3) - source: 2 at post.md:28
- [x] "The conversion fell from 0.8333 to 0.0050, with no error." (recap-5) - source: 0.8333 at post.md:10, 0.0050 at post.md:10
- [x] "And 10 evaluation cases test the tools, with no model at all." (recap-7) - source: 10 at post.md:40
- [x] By hand: "1 plus that number" is the 1.0 in `da / (1.0 + da)` (X = k tau / (1 + k tau)), not schemas.py:467 - source: unit_slip.py:38 and unit_slip.py:5
- [x] By hand: the chart's full bar of 1 is the scale of a conversion (0 to 1), not evaluate.py:22 - source: unit_slip.py:5
- [x] By hand: "01" is part of the case file name, not unit_slip.py:4 - source: 01-cstr-first-order.json
- [x] By hand: the agent layer was added in November (both PRs merged 2026-11-18) - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/20 and https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/22
- [x] By hand: "wrong by more than 100 times": 0.8333 / 0.0050 is about 167 - source: post.md:64 and unit_slip.expected
- [x] By hand: the example input of the reactor tools uses volumetric_flow 0.004 - source: schemas.py:348
- [x] By hand: the runner returns one of four typed errors and raises any other exception as a bug - source: runner.py:9 and runner.py:19
- [x] By hand: each evaluation case names the hand-checked test it came from and its tolerance - source: 01-cstr-first-order.json:4 and post.md:40
- [x] By hand: "Not tested yet: whether a model actually reads the units" - source: post.md:42
