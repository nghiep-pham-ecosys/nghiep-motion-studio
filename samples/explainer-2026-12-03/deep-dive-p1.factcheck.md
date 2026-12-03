# Fact check: Lab to Prod: three process models, each tested against a closed-form answer

Reviewed-by: Pham Quoc Nghiep (batch approval in chat, 2026-12-03)
Date: 2026-12-05
Narration: 4865284dadbc

Source: the lab-to-prod post 2026-12-05-deep-dive-p1 (https://nghiep-pham-ecosys.github.io/lab-to-prod/posts/three-process-models-tested-against-closed-form-answers/) and its merged work.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

DRAFT for Nghiep's review (written by the lane on 2026-12-03): nothing is ticked, so the gate's fact check fails
until a person checks each claim, ticks it and writes their name after `Reviewed-by:`. The source is the Saturday
deep dive (calendar item 2026-12-05 deep-dive-p1), not a daily note: post.md is the blog article at lab-to-prod
e96530b, and its real address is https://nghiep-pham-ecosys.github.io/lab-to-prod/posts/three-process-models-tested-against-closed-form-answers/
(the builder writes a /notes/ link above and in the description; fix that link before upload). The unit and test
files are process-sim-lab at the merge commit of PR #7 (370a2aa). `python closed_form_mutations.py` was run on
that checkout on 2026-12-03 and its output equals closed_form_mutations.expected. The lines marked "by hand" hold
numbers the voice says in words (the number guard does not see them).

- [x] The work behind the post: psl-cstr-skeleton in process-sim-lab, merged 2026-11-13: Week 1 skeleton: a Stream type and an isothermal CSTR for a first-order reaction A to B, tested against the analytic conversion X = k tau / (1 + k tau) and a mole balance (8 tests). - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/2
- [x] The work behind the post: psl-pfr-mixer-splitter in process-sim-lab, merged 2026-11-17: An isothermal first-order PFR (X = 1 - exp(-k tau)), a mixer and a splitter, with 17 tests on hand-derived values; 2000 CSTRs in series come within 2e-4 of the PFR. - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/6
- [x] The work behind the post: psl-flash-rachford-rice in process-sim-lab, merged 2026-11-17: An isothermal flash drum with given K-values: bubble and dew checks first, then bisection of the Rachford-Rice equation on [0, 1], tested on cases with a known exact answer. - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/7
- [x] Code card: cstr.py lines 66-68, shown unchanged - source: cstr.py:66
- [x] Code card: pfr.py lines 69-72, shown unchanged - source: pfr.py:69
- [x] Code card: flash.py lines 66-68, shown unchanged - source: flash.py:66
- [x] Code card: test_cstr.py lines 11-18, shown unchanged - source: test_cstr.py:11
- [x] Code card: test_pfr.py lines 12-20, shown unchanged - source: test_pfr.py:12
- [x] Code card: test_flash.py lines 20-23, shown unchanged - source: test_flash.py:20
- [x] Code card: test_flash.py lines 43-47, shown unchanged - source: test_flash.py:43
- [x] Code card: closed_form_mutations.py lines 21-33, shown unchanged - source: closed_form_mutations.py:21
- [x] Output card: closed_form_mutations.expected lines 1-3 equal a fresh run of its script - source: closed_form_mutations.expected:1
- [x] Output card: closed_form_mutations.expected lines 4-8 equal a fresh run of its script - source: closed_form_mutations.expected:4
- [x] Output card: closed_form_mutations.expected lines 4-5 equal a fresh run of its script - source: closed_form_mutations.expected:4
- [x] Code card: test_pfr.py lines 56-67, shown unchanged - source: test_pfr.py:56
- [x] Code card: test_flash.py lines 27-34, shown unchanged - source: test_flash.py:27
- [x] Code card: flash.py lines 146-148, shown unchanged - source: flash.py:146
- [x] Code card: test_flash.py lines 70-79, shown unchanged - source: test_flash.py:70
- [x] Output card: closed_form_mutations.expected lines 6-6 equal a fresh run of its script - source: closed_form_mutations.expected:6
- [x] Code card: pfr.py lines 71-72, shown unchanged - source: pfr.py:71
- [x] Code card: test_pfr.py lines 85-90, shown unchanged - source: test_pfr.py:85
- [x] Code card: flash.py lines 109-111, shown unchanged - source: flash.py:109
- [x] Code card: test_flash.py lines 86-92, shown unchanged - source: test_flash.py:86
- [x] "Part 1 of the Deep dive series" (intro card) - source: 1 at post.md:87
- [x] "4 of 5, 4 of 8, 8 of 12." (intro-8) - source: 4 at post.md:11, 5 at post.md:11, 8 at post.md:11, 12 at post.md:11
- [x] "cstr.py: the stirred tank, merged in PR #2" (three-models panel) - source: 2 at post.md:29
- [x] "And the conversion is Da over 1 plus Da." (three-models-15) - source: 1 at work.yaml (psl-cstr-skeleton):5
- [x] "pfr.py: the plug-flow reactor, merged in PR #6" (three-models panel) - source: 6 at post.md:30
- [x] "X equals 1 minus e to the minus k tau." (three-models-17) - source: 1 at post.md:85
- [x] "flash.py: the Rachford-Rice function, merged in PR #7" (three-models panel) - source: 7 at post.md:31
- [x] "Each term is z i, times K i minus 1, over 1 plus psi times K i minus 1." (three-models-26) - source: 1 at post.md:33
- [x] "For the stirred tank, tau is 500 seconds, and k tau is 5." (the-exact-test-cases-2) - source: 500 at post.md:29, 5 at post.md:29
- [x] "Then the conversion must be 5 over 6, to 12 decimal places." (the-exact-test-cases-3) - source: 5 at test_cstr.py:18, 6 at test_cstr.py:18, 12 at test_cstr.py:18
- [x] "Pick k tau equal to ln 2. Then e to the minus k tau is one half." (the-exact-test-cases-5) - source: 2 at post.md:85
- [x] "With z equal to 0.4 and 0.6, and K equal to 3 and 0.2, psi is 0.2." (the-exact-test-cases-9) - source: 0.4 at post.md:31, 0.6 at post.md:31, 3 at post.md:31, 0.2 at post.md:31
- [x] "Pick psi equal to 0.25." (the-exact-test-cases-12) - source: 0.25 at post.md:36
- [x] "A script copies the repository at the merge commit of PR #7." (the-experiment-3) - source: 7 at post.md:47
- [x] "Then the PFR loses expm1, and uses 1 minus exp instead." (the-experiment-9) - source: 1 at post.md:56
- [x] "5 of 5, 8 of 8 and 12 of 12 tests pass." (the-experiment-13) - source: 5 at post.md:85, 8 at post.md:72, 12 at post.md:74
- [x] "Full bar: 8 tests" (the-experiment panel) - source: 8 at post.md:11
- [x] "CSTR: plug-flow formula: 1 (1 of 5)" (the-experiment panel) - source: 1 at post.md:30, 5 at post.md:71
- [x] "PFR: stirred-tank formula: 4 (4 of 8)" (the-experiment panel) - source: 4 at post.md:72, 8 at post.md:72
- [x] "PFR: 1 - exp instead of expm1: 1 (1 of 8)" (the-experiment panel) - source: 1 at post.md:56, 8 at post.md:73
- [x] "Flash: z_i left out: 4 (4 of 12)" (the-experiment panel) - source: 4 at test_flash.py:102, 12 at post.md:74
- [x] "Flash: no bubble-point check: 1 (1 of 12)" (the-experiment panel) - source: 1 at flash.py:14, 12 at post.md:75
- [x] "Tests that caught each bug: full bar 8" (the-experiment panel) - source: 8 at post.md:11
- [x] "X = 5/6 in the stirred tank" (swapping-the-reactor-for panel) - source: 5 at post.md:29, 6 at post.md:29
- [x] "X = 1/2 at k tau = ln 2" (swapping-the-reactor-for panel) - source: 1 at post.md:29, 2 at post.md:29
- [x] "X = 0.9 at k tau = ln 10" (swapping-the-reactor-for panel) - source: 0.9 at post.md:85, 10 at post.md:85
- [x] "The limit of 2000 tanks in series" (swapping-the-reactor-for panel) - source: 2000 at post.md:86
- [x] "5 over 6, one half, and 0.9 at k tau equal to ln 10." (swapping-the-reactor-for-12) - source: 5 at post.md:85, 6 at post.md:85, 0.9 at post.md:85, 10 at post.md:85
- [x] "And one more: the limit of 2000 tanks in series." (swapping-the-reactor-for-13) - source: 2000 at post.md:86
- [x] "test_pfr.py: 2000 stirred tanks against one plug-flow reactor" (swapping-the-reactor-for panel) - source: 2000 at post.md:86
- [x] "N equal tanks in series give 1 minus, 1 plus k tau over N, to the minus N." (swapping-the-reactor-for-16) - source: 1 at post.md:87
- [x] "With 2000 tanks, the series must come within 2e-4 of the PFR." (swapping-the-reactor-for-18) - source: 2000 at work.yaml (psl-pfr-mixer-splitter):5, 4 at work.yaml (psl-pfr-mixer-splitter):5
- [x] "The equal-split case has z equal to 0.5 and 0.5, and K equal to 2 and 0.5." (a-symmetric-case-hid-a-b-5) - source: 0.5 at post.md:96, 2 at post.md:96
- [x] "With equal z, every term of f carries the same factor, 0.5." (a-symmetric-case-hid-a-b-8) - source: 0.5 at post.md:99
- [x] "Dropping it multiplies f by 2." (a-symmetric-case-hid-a-b-9) - source: 2 at post.md:100
- [x] "The bisection lands on psi equal to 0.5 either way." (a-symmetric-case-hid-a-b-12) - source: 0.5 at post.md:101
- [x] "Full bar: psi = 0.5" (a-symmetric-case-hid-a-b panel) - source: 0.5 at post.md:99
- [x] "Exact answer: 0.2 (0.2)" (a-symmetric-case-hid-a-b panel) - source: 0.2 at post.md:31
- [x] "With z_i left out: 0.375 (0.375)" (a-symmetric-case-hid-a-b panel) - source: 0.375 at post.md:102
- [x] "The unequal split: psi with and without the bug: full bar 0.5" (a-symmetric-case-hid-a-b panel) - source: 0.5 at post.md:96
- [x] "With z equal to 0.4 and 0.6, psi moved from the exact 0.2 to 0.375." (a-symmetric-case-hid-a-b-14) - source: 0.4 at post.md:101, 0.6 at post.md:101, 0.2 at post.md:31, 0.375 at post.md:102
- [x] "The liquid mole fractions must sum to 1." (the-property-that-caught-12) - source: 1 at post.md:117
- [x] "Full bar: 2" (the-property-that-caught panel) - source: 2 at post.md:29
- [x] "Correct model: 1 (1)" (the-property-that-caught panel) - source: 1 at post.md:87
- [x] "With z_i left out: 1.2143 (1.2143)" (the-property-that-caught panel) - source: 1.2143 at post.md:118
- [x] "Sum of the liquid mole fractions: full bar 2" (the-property-that-caught panel) - source: 2 at test_flash.py:112
- [x] "They summed to 1.2143." (the-property-that-caught-14) - source: 1.2143 at post.md:118
- [x] "sum x_i - 1 = -psi * f(psi)" (the-property-that-caught card) - source: 1 at post.md:33
- [x] "x_i = z_i / (1 + psi a_i), and sum z_i = 1" (the-property-that-caught card) - source: 1 at post.md:118
- [x] "For psi > 0: the sum is 1 exactly when f(psi) = 0" (the-property-that-caught card) - source: 0 at post.md:126, 1 at post.md:126
- [x] "Write x i as z i over 1 plus psi a i. The z i sum to 1." (the-property-that-caught-16) - source: 1 at post.md:33
- [x] "Then the sum of x, minus 1, is minus psi times f of psi." (the-property-that-caught-17) - source: 1 at post.md:33
- [x] "So for psi above zero, the fractions sum to 1 exactly when f is zero." (the-property-that-caught-18) - source: 1 at post.md:126
- [x] "pfr.py: expm1, not 1 - exp" (two-edge-cases panel) - source: 1 at post.md:56
- [x] "1 minus exp gives the same conversion as minus expm1, for any normal input." (two-edge-cases-3) - source: 1 at post.md:134
- [x] "One test, at k tau equal to 1e-12, checks 11 decimal places of X over Da." (two-edge-cases-5) - source: 12 at post.md:135, 11 at post.md:136
- [x] "There, the sum of z i times K i is 0.55, below 1." (two-edge-cases-10) - source: 0.55 at post.md:139, 1 at post.md:33
- [x] by hand: "Every bug was caught by at least one test" and "Three of the five bugs were caught by a single test" (CSTR plug-flow formula, PFR 1 - exp, flash bubble-point check) - source: closed_form_mutations.expected lines 4-8
- [x] by hand: "In both cases, every property test passed" for the two swapped reactor formulas - source: closed_form_mutations.expected lines 4-5 (the failing tests are the closed-form ones and the tanks-in-series test) and post.md section "Swapping the two reactor formulas"
- [x] by hand: "Four flash tests caught the missing z i", one of them the property test conserves moles and keeps state - source: closed_form_mutations.expected line 7
- [x] by hand: "Pick k tau equal to ln 2. Then e to the minus k tau is one half" and the conversion is "exactly one half" - source: test_pfr.py lines 12-20, post.md table
- [x] by hand: "With two components, it becomes linear in psi" and "Five bugs is a small sample" - source: post.md lines on the flash case and "What this experiment does not show"
