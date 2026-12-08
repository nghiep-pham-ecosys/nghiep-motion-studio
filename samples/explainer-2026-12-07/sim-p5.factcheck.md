# Fact check: Lab to Prod: more passes will not fix this recycle loop

Reviewed-by: Pham Quoc Nghiep (batch approval in chat, 2026-12-08)
Date: 2026-12-07
Narration: 5af61858e3ec

Source: the lab-to-prod post 2026-12-07-sim-p5 (https://nghiep-pham-ecosys.github.io/lab-to-prod/notes/2026-12-07-sim-p5/) and its merged work.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

DRAFT for Nghiep's review (written by the lane on 2026-12-07): nothing is ticked, so the gate's fact check fails
until a person checks each claim, ticks it and writes their name after `Reviewed-by:`. The post folder is the
lab-to-prod copy at 1b1711f; flowsheet.py and test_flowsheet.py are src/process_sim_lab/flowsheet.py and
tests/test_flowsheet.py of process-sim-lab at the merge commit of PR #11 (69451f6). `python recycle_loop.py` was run
on 2026-12-07 and its output equals recycle_loop.expected. The lines marked "by hand" hold numbers the voice says
in words (the number guard does not see them) or a number the guard matched to a line with another meaning.

Checked on 2026-12-08: the post folder equals lab-to-prod 1b1711f and flowsheet.py and test_flowsheet.py equal
process-sim-lab 69451f6 (byte compare); PR #11 is merged (2026-11-17, merge commit 69451f6); a fresh
`python recycle_loop.py` equals recycle_loop.expected; the 37 tests of tests/test_flowsheet.py pass at 69451f6; every
code and output card in scenes.json equals its file lines; with q unbounded the same script needs 5 Wegstein passes at
p = 0.1 and 0.05, so the slowdown to 27 and 60 comes from the bound.

- [x] The work behind the post: psl-recycle-flowsheet in process-sim-lab, merged 2026-11-17: A sequential-modular flowsheet read from JSON: the solver tears the recycle stream and converges it by direct substitution or Wegstein to 1e-10. On a mixer, CSTR and flash loop with a purge, every unit balance and the overall balance close within 1e-6. - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/11
- [x] Code card: flowsheet.py lines 8-21, shown unchanged - source: flowsheet.py:8
- [x] Code card: recycle_loop.py lines 20-25, shown unchanged - source: recycle_loop.py:20
- [x] Output card: recycle_loop.expected lines 1-5 equal a fresh run of its script - source: recycle_loop.expected:1
- [x] Output card: recycle_loop.expected lines 6-6 equal a fresh run of its script - source: recycle_loop.expected:6
- [x] Code card: test_flowsheet.py lines 243-250, shown unchanged - source: test_flowsheet.py:243
- [x] Code card: flowsheet.py lines 638-651, shown unchanged - source: flowsheet.py:638
- [x] Code card: test_flowsheet.py lines 271-275, shown unchanged - source: test_flowsheet.py:271
- [x] Output card: recycle_loop.expected lines 7-10 equal a fresh run of its script - source: recycle_loop.expected:7
- [x] Code card: test_flowsheet.py lines 256-260, shown unchanged - source: test_flowsheet.py:256
- [x] "It is part 5 of the Simulation notes." (intro-7) - source: 5 at post.md:91
- [x] "Plain substitution needs 34, 98 and 199 passes." (intro-9) - source: 34 at post.md:10, 98 at post.md:57, 199 at post.md:57
- [x] "Wegstein needs 5, 5 and 27." (intro-10) - source: 5 at post.md:65, 27 at post.md:65
- [x] "The solver tears the recycle stream and converges it to 1e-10." (the-work-3) - source: 10 at work.yaml (psl-recycle-flowsheet):5
- [x] "Feed: 10 mol/s of A" (the-test-loop card) - source: 10 at post.md:39
- [x] "Mixer, then a stirred tank: A to B, X = 0.5" (the-test-loop card) - source: 0.5 at post.md:90
- [x] "Splitter: purge a fraction p, recycle 1 - p" (the-test-loop card) - source: 1 at post.md:77
- [x] "A feed of 10 mol/s of A." (the-test-loop-3) - source: 10 at post.md:39
- [x] "Its Damkohler number is 1, so it converts half of what comes in." (the-test-loop-5) - source: 1 at post.md:31
- [x] "The reactor uses its closed form: the outlet A is the inlet over 1 plus Da." (the-test-loop-13) - source: 1 at test_flowsheet.py:8
- [x] "Then both flows are multiplied by 1 minus p, and that is the new recycle." (the-test-loop-16) - source: 1 at post.md:31
- [x] "And it keeps 1 minus p of it." (the-loop-gain-6) - source: 1 at post.md:31
- [x] "Every pass multiplies the moles in the recycle by 1 minus p." (the-loop-gain-8) - source: 1 at post.md:31
- [x] "At a purge of 0.5, the error halves each pass." (the-loop-gain-12) - source: 0.5 at post.md:10
- [x] "At 0.1, it keeps 0.9 of itself each time." (the-loop-gain-13) - source: 0.1 at post.md:41, 0.9 at test_flowsheet.py:244
- [x] "Passes from a zero first guess to a scaled residual of 1e-10." (plain-substitution-2) - source: 10 at post.md:33
- [x] "At a purge of 0.5, plain substitution needs 34 passes." (plain-substitution-3) - source: 0.5 at post.md:10, 34 at post.md:10
- [x] "At 0.2?" (plain-substitution-4) - source: 0.2 at post.md:10
- [x] "98 passes." (plain-substitution-5) - source: 98 at post.md:10
- [x] "And at 0.1, 199 passes." (plain-substitution-6) - source: 0.1 at post.md:10, 199 at post.md:57
- [x] "The script also prints 0.05: 393 passes." (plain-substitution-7) - source: 0.05 at post.md:79, 393 at post.md:79
- [x] "Because the gain moves closer to 1." (plain-substitution-9) - source: 1 at post.md:31
- [x] "The default limit of the library is 100 passes." (plain-substitution-11) - source: 100 at post.md:37
- [x] "So at a purge of 0.1, direct substitution fails." (plain-substitution-12) - source: 0.1 at post.md:10
- [x] "With a purge of 0.1, 100 passes of direct substitution are not enough." (plain-substitution-16) - source: 0.1 at post.md:10, 100 at test_flowsheet.py:244
- [x] "One test gives a direct run 500." (plain-substitution-19) - source: 500 at test_flowsheet.py:238
- [x] "Then q is s over s minus 1, and the next guess mixes x and g with that weight." (wegstein-4) - source: 1 at post.md:31
- [x] "It needs 5 passes at a purge of 0.5, and 5 at 0.2." (wegstein-11) - source: 5 at post.md:57, 0.5 at post.md:10, 0.2 at post.md:10
- [x] "But at 0.1, it needs 27." (wegstein-12) - source: 0.1 at post.md:10, 27 at post.md:65
- [x] "And at 0.05, 60." (wegstein-13) - source: 0.05 at post.md:79, 60 at recycle_loop.expected:5
- [x] "test_flowsheet.py: q is bounded to -5" (wegstein panel) - source: 5 at post.md:41
- [x] "The library bounds q between -5 and 0." (wegstein-16) - source: 5 at post.md:65, 0 at flowsheet.py:26
- [x] "This test uses a slope of 0.9, the gain at a purge of 0.1." (wegstein-17) - source: 0.9 at test_flowsheet.py:244, 0.1 at test_flowsheet.py:8
- [x] "That gives q equal to -9." (wegstein-18) - source: 9 at test_flowsheet.py:272
- [x] "And the bound cuts it to -5." (wegstein-19) - source: 5 at post.md:65
- [x] "So the closer the gain gets to 1, the more Wegstein is held back." (wegstein-21) - source: 1 at post.md:31
- [x] "Still, 27 passes against 199." (wegstein-23) - source: 27 at post.md:10, 199 at post.md:10
- [x] "Then the gain is exactly 1. Nothing ever leaves the loop." (no-purge-2) - source: 1 at post.md:31
- [x] "After pass 1 it holds 10 mol/s." (no-purge-4) - source: 1 at recycle_loop.expected:7, 10 at recycle_loop.expected:7
- [x] "After pass 2, 20 mol/s." (no-purge-5) - source: 2 at recycle_loop.expected:8, 20 at recycle_loop.expected:8
- [x] "After pass 3, 30 mol/s." (no-purge-6) - source: 3 at recycle_loop.expected:9, 30 at recycle_loop.expected:9
- [x] "The script gives it 2000 passes." (no-purge-11) - source: 2000 at recycle_loop.py:66
- [x] "Everything is recycled, so the moles pile up by 10 mol/s every pass." (no-purge-14) - source: 10 at test_flowsheet.py:257
- [x] "Passes to 1e-10 by purge fraction" (the-results panel) - source: 10 at post.md:57
- [x] "Passes for each method and purge fraction; full bar: 500" (the-results panel) - source: 500 at test_flowsheet.py:238
- [x] "Direct, 0.5: 34 (34)" (the-results panel) - source: 0.5 at post.md:18, 34 at post.md:18
- [x] "Direct, 0.2: 98 (98)" (the-results panel) - source: 0.2 at post.md:19, 98 at post.md:19
- [x] "Direct, 0.1: 199 (199)" (the-results panel) - source: 0.1 at post.md:20, 199 at post.md:20
- [x] "Direct, 0.05: 393 (393)" (the-results panel) - source: 0.05 at post.md:79, 393 at post.md:79
- [x] "Wegstein, 0.1: 27 (27)" (the-results panel) - source: 0.1 at post.md:10, 27 at post.md:10
- [x] "Wegstein, 0.05: 60 (60)" (the-results panel) - source: 0.05 at post.md:79, 60 at recycle_loop.expected:5
- [x] "Passes to 1e-10 by purge fraction: full bar 500" (the-results panel) - source: 10 at post.md:57, 500 at test_flowsheet.py:238
- [x] "At a purge of 0.1, 27 passes against 199." (the-results-4) - source: 0.1 at post.md:10, 27 at post.md:10, 199 at post.md:10
- [x] "And at 0.05, 60 against 393." (the-results-5) - source: 0.05 at post.md:79, 60 at recycle_loop.expected:5, 393 at post.md:79
- [x] "A to B keeps the moles, so the gain is exactly 1 - p" (the-limits panel) - source: 1 at post.md:31
- [x] "A small purge means a gain close to 1." (the-limits-7) - source: 1 at post.md:45
- [x] "Close to 1: use an accelerator" (the-limits panel) - source: 1 at post.md:45
- [x] "Equal to 1: check the mass balance, not the solver" (the-limits panel) - source: 1 at post.md:45
- [x] "Close to 1, use an accelerator, like Wegstein." (the-limits-10) - source: 1 at post.md:45
- [x] "Equal to 1, check the mass balance, not the solver." (the-limits-11) - source: 1 at post.md:45
- [x] "Each pass shrinks the error by the loop gain, 1 - p" (recap card) - source: 1 at post.md:77
- [x] "Plain substitution: 34, 98, 199 passes" (recap card) - source: 34 at post.md:10, 98 at post.md:10, 199 at post.md:10
- [x] "Wegstein: 5, 5, 27 passes" (recap card) - source: 5 at post.md:10, 27 at post.md:10
- [x] "In this loop, each pass shrinks the error by the loop gain, 1 minus p." (recap-3) - source: 1 at post.md:77
- [x] "Plain substitution needed 34, 98 and 199 passes." (recap-4) - source: 34 at post.md:10, 98 at post.md:57, 199 at post.md:57
- [x] "Wegstein needed 5, 5 and 27." (recap-6) - source: 5 at post.md:57, 27 at post.md:57
- [x] "At 0.1, its bounded step slows it down." (recap-7) - source: 0.1 at post.md:41
- [x] "With no purge, the recycle grows by 10 mol/s every pass." (recap-8) - source: 10 at post.md:59
- [x] By hand: "a scaled residual below ten to the minus ten" (the-recycle-loop) is the library's default tol, 1e-10 - source: flowsheet.py:13-14 and TearSettings tol = 1e-10
- [x] By hand: "Its Damkohler number is 1, so it converts half of what comes in" is Da = k V / Q = 1, X = 0.5 - source: recycle_loop.py:4-5
- [x] By hand: "At a purge of 0.5, the error halves each pass" is the loop gain 1 - p = 0.5 - source: recycle_loop.py:8-9, recycle_loop.expected:2
- [x] By hand: "Each time the purge halves, the passes roughly double": 98 at 0.2 to 199 at 0.1, 199 at 0.1 to 393 at 0.05 - source: recycle_loop.expected:3-5
- [x] By hand: "For a variable that responds linearly, the step lands on the fixed point at once" and "its first step is plain substitution, because a secant needs two points" - source: flowsheet.py:23-25
- [x] By hand: "q equal to -9" and "the bound cuts it to -5" come from the slope 0.9 in test_q_is_bounded, matched by the guard to other lines of the post - source: test_flowsheet.py:271-275
- [x] By hand: "100 passes" in the plain-substitution part is the default max_iter of the library and of the post, and "500" is the max_iter the test gives the direct run at p = 0.2 - source: flowsheet.py TearSettings max_iter = 100, post.md (the default limit of 100), test_flowsheet.py:238
