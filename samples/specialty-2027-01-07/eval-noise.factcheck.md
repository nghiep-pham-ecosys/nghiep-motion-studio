# Fact check: LLM Evals: Is 86% Really Better Than 82%?

Reviewed-by:
Date: 2027-01-07
Narration: 593fcd56d9ba
Re-checked: 2026-12-28 a second Claude Code agent, not the writer (the text of commit db06825; it made the corrections itself)

Draft of 2026-12-28, by the writer. A ticked line was compared with its source on 2026-12-28. A second agent checked every factual line,
computed the chances again with its own code the same day, and corrected the text. The opinion lines wait for Nghiep.

Source: the study lesson eval-noise.md. Every page below was opened on 2026-12-28. `eval_noise.py` was run on the same day with Python 3.12.3, and its
output equals eval_noise.expected.

How it is new: the video on agent benchmarks (2026-12-11) says that a gap can sit inside the error bars, and does not compute it. The video on RAG metrics
(2026-12-21) is about other scores. No earlier video counts fixed and broken cases.

Read these first:

- No model was called. "The same prompt, run twice" is a calculation: 50 separate cases, each right with a chance of 82 %. The numbers are exact, so
  they depend on no seed.
- The 35 % holds when each case is right with a chance of 82 %. For others it is 31 to 38 %, and 12 % when 40 of 50 cases never change. A model that always
  gives the same answers has 0 %. The video says it. Among prompts with 82 % on average, 35 % is close to the top: easy and hard cases bring it down.
- The 35 % compares two scores and does not use that the cases are the same. The coin test does (a paired comparison).
- "As one-sided by a coin" means lopsided, in one direction or the other. The test is two-sided, so the 6, 8, 10 line is 2.5 % in each direction.
- The best of ten prompts takes the ten runs as separate. Prompts that fail on the same cases have a less lucky winner.
- "Up to 22 %" is the upper limit for 10 separate comparisons, each with at most 2.5 % for "better by luck". The first draft said 40 %, which also counts prompts
  that look worse by luck. The real chance is lower: 8 % for ten equal prompts at 82 % against one old run on 50 cases (simulation, not stored).
- The four counts 34, 0, 9 and 7 are an invented example. The video says it.

- [x] Code cards: eval_noise.py lines 10-15, 18-21 and 40-43, shown unchanged - source: eval_noise.py:10
- [x] Output cards: eval_noise.expected lines 1-8, 10-15, 17-20, 29-37 and 39-44 equal a fresh run - source: eval_noise.expected:1
- [x] 82 % of 50 is 41, 86 % is 43, so 4 points are 2 cases - source: arithmetic
- [x] A prompt at 82 %, run twice on 50 cases: the second run is ahead by 2 cases or more in 34.8 % of the tries - source: eval_noise.expected:3 (checked with a simulation of 40,000 pairs, not stored: 34.9 %)
- [x] 39 and 44 right answers are normal for such a prompt - source: arithmetic, the standard deviation is 2.7 cases around 41
- [x] Two cases: both right 67 %, both wrong 3 %, one right 30 % - source: arithmetic, 0.82 x 0.82 and 0.18 x 0.18
- [x] 200 cases: 16 %; 500: about 5 %; 1,000: about 1 % - source: eval_noise.expected:5-7
- [x] Other prompts: 38 % at a rate of 50 %, 31 % at 90 %, 32 % with easy and hard cases (32.5), 12 % with 40 fixed cases - source: eval_noise.expected:11-15
- [x] An eval score is a sample and needs an error bar - source: https://arxiv.org/abs/2411.00640 ("Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations", Evan Miller, 1 November 2024)
- [x] 86 % on 50 cases fits true rates from 74 to 93 %; on 200 cases 81 to 90; on 1,000 cases 84 to 88 - source: eval_noise.expected:18-20
- [x] The Wilson method gives such an interval, and it is good for small tests - source: https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm ("The Wilson method for calculating confidence intervals for proportions") and https://en.wikipedia.org/wiki/Binomial_proportion_confidence_interval ("can be safely employed with small samples")
- [x] The best of 3, 10 and 20 equal prompts shows 86.5, 89.9 and 91.4 % on average; the best of 10 with easy and hard cases 89.0 % - source: eval_noise.expected:23-27
- [x] The more comparisons, the more often one looks good by luck - source: https://en.wikipedia.org/wiki/Multiple_comparisons_problem ("The larger the number of inferences made in a series of tests, the more likely erroneous inferences become")
- [x] 2 fixed and 0 broken: 50 %; 9 and 7: 80 % - source: eval_noise.expected:30-31
- [x] The coin for the changed cases is the exact form of McNemar's test - source: https://en.wikipedia.org/wiki/McNemar%27s_test ("compared to a binomial distribution with size parameter n = b + c and p = 0.5")
- [x] Anthropic recommends to compare in pairs - source: https://www.anthropic.com/research/statistical-approach-to-model-evals ("Recommendation #4: Analyze paired differences")
- [x] 5 to 0: 6.2 %; 6 to 0: 3.1 %, which is 2 in 64; 8 fixed with one broken; 10 fixed with two broken - source: eval_noise.expected:32-37
- [x] Ten comparisons at 5 %, half of it on each side: at least one looks better by luck in up to 22 % - source: arithmetic, 1 - 0.975^10 = 0.224
- [x] A model that gives the same answers every time never beats itself - source: arithmetic, the two scores are equal
- [x] A real step of 4 points: with 50 cases it shows in 5 % and 1 % of the tries, with 200 in 30 % and 81 %, with 500 in 70 % (fixes 8 %, breaks 4 %) - source: eval_noise.expected:41-43 (the first column was checked with a simulation of 20,000 tries for 50 and 200 cases, not stored: 4.4 % and 30.2 %)
- [x] Questions about one document are not separate cases - source: https://www.anthropic.com/research/statistical-approach-to-model-evals ("consist of groups of closely related questions")
- [x] The author's simulation library has 25 evaluation cases, 25 of 25 pass, and no LLM is called - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/37 ("evaluate 25/25"), pull request 45 of 2026-12-26 ("25/25 evaluation cases pass") and docs/agent.md there ("No LLM is called by the library or its tests")
- [x] Quiz: 7 fixed and 1 broken is 7.0 %, over the line of 5 % - source: eval_noise.expected:34
- [ ] Opinion of the author: run the old prompt twice first, then count fixed and broken cases and not points; under the 6, 8, 10 line, write "no difference seen"; the limit is that "not seen" is not "not there", because 50 cases show only big steps - source: the author; new for this video. Waiting for Nghiep
- [ ] Opinion of the author: if the new prompt is shorter or cheaper, take it without a proof, but don't put the 4 points on a slide - source: the author; new for this video. Waiting for Nghiep
- [ ] Opinion of the author: change a prompt in small steps, one thing at a time, because a change that breaks nothing is cheaper to prove - source: the author; follows from the last table of the script. Waiting for Nghiep
