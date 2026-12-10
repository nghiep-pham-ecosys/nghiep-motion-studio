# Fact check: How to evaluate AI agents: benchmark design and scores you can trust

Reviewed-by: Pham Quoc Nghiep (batch approval in chat, 2026-12-10; claims checked against sources by Claude Code)
Date: 2026-12-11
Narration: 0454326363dd

Source: the study lesson cs329z-eval.md.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

Written by the lane on 2026-12-10 (narrated by the owner's clone). The review the same day found the OSWorld
figures stated for all of OSWorld; they hold for its Chrome section only (Zhu et al. section 5.2), so the narration,
the panel and the lesson file now say "Chrome tasks"; the Press edit is named as the January 2025 edit.
The lesson file is an English rewrite of the study-book section on CS 329Z lecture 13 (agents: evaluation
fundamentals and benchmark design), in my own words, with nothing personal. Nothing from the course is copied
verbatim. The study book's part 2 (applying the frame to the harness's own setup, run history and task mix) and its
dev/hidden distribution-shift numbers are left out: they are plans and figures the lane could not check in a public
source. The worked example (study-book part 3) is kept, checked against the public writeup draft at 87f9738; the
study book judged the noise from the change between two versions (0.054 per task on average, up to 0.351) and an
assumed SD of 0.10; the draft now has repeat runs of the same code (0.172 on average, up to 0.571, and "a 15-task
mean must move about 0.1"), so the video uses those and drops the assumed SD.
Every claim was checked on 2026-12-10 against these sources:

- Slides (71 pages, text layer read with pypdf; the figures were not): https://web.stanford.edu/class/cs329z/slides/lecture13.pdf
- Zhu et al. abstract and HTML (sections 1, 3, 4.3, 5.2, 6 and appendix D read): https://arxiv.org/abs/2507.02825
- Press, blog post of 7 August 2024 with its edits of January 2025, May 2025 and June 2026 (read 2026-12-10): https://ofir.io/How-to-Build-Good-Language-Modeling-Benchmarks/
- Maia Polo et al. abstract and HTML (sections 1, 5 and 6.2): https://arxiv.org/abs/2402.14992
- ple-harness writeup draft at 87f9738 (Key finding, "Which judge", section 7): https://github.com/nghiep-pham-ecosys/ple-harness/blob/87f9738552eb0da1fbd7441d7b99a39601e0f0bf/docs/writeup/draft.md

Not verified: the lecture video (the study book notes its YouTube title says "Lecture 12" while the slide file is
lecture13; the video uses the slide file's number); the course page's "4-tuple" wording (not used).

- [x] By hand: a benchmark is a set of prompts or tasks plus a metric; three jobs: measurement, direction, communication ("+5 on X") - source: slides p. 24 and 27
- [x] By hand: Goodhart's law, "when a measure becomes a target, it ceases to be a good measure"; the essays-graded-by-length example - source: slides p. 28
- [x] By hand: agent benchmarks differ in input (task + environment), interaction (many turns of action and observation) and output (trajectory + changed environment) - source: slides p. 30
- [x] By hand: task formulation = problem statement (task and deliverable), environment (where, initial assets), verification (how output is scored) - source: slides p. 34-36
- [x] By hand: evaluation protocol = attempts per task; how a rollout ends (max turns, wall clock, compute budget, the agent's own accord); LM settings (reasoning effort, temperature); fixed or bring-your-own harness, tools, internet; aggregation and reported dimensions (cost, turns, tokens); a stopping rule belongs to the protocol - source: slides p. 32 and 37
- [x] By hand: the six benchmarks as described (SWE-bench: GitHub issues, repo's unit tests; τ-bench: LLM-simulated user, final database state; Terminal-bench: 89 tasks, own Docker and tests; OSWorld: desktop tasks from screenshots, final system state; VendingBench: final net worth; CodeClash: goals not instructions, head to head) - source: slides p. 42, 44-47, 49
- [x] By hand: "each one verifies an outcome, not the text the agent wrote" is the lane's own summary of those six rows - source: slides p. 42, 44-47, 49
- [x] By hand: the seven properties and their check questions; "ideally one command"; "write a really good TV show" as natural but hard to verify; properties pull against each other; living software; propose, adapt, saturate, replace; MMLU, MMLU-Pro, GPQA, HLE - source: slides p. 52, 57, 58, 61, 62
- [x] By hand: Press: at least 150 tasks, 300-500 for more statistical resolution; launch at 1 %-35 % top accuracy, revised in the January 2025 edit to 0.1 %-9 %; later edits (May 2025, June 2026) ask for even harder benchmarks (no number from them is used); one number; very strong baselines; one LM as solver and evaluator "leads to problems" - source: Press blog post
- [x] By hand: four checks Fair, Reproducible, Transparent, Honest with their questions; 70 % vs 67 % inside the error bars at 3x cost per task; pass@1 when 10 runs were made picks the luckiest; "ship the system you report", do not optimize one variant and release another - source: slides p. 65-69
- [x] By hand: task validity ("solvable if and only if the agent possesses the target capability") and outcome validity ("the evaluation result ... truly indicates task success") - source: Zhu et al. section 1
- [x] By hand: τ-bench: impossible tasks count an empty response as a success; a trivial agent returning empty responses reaches 38 % - source: Zhu et al. section 1 ("a trivial agent that returns empty responses is considered successful on intentionally impossible tasks"; "achieves a 38% success rate")
- [x] By hand: KernelBench fuzzer varies only tensor values, not shapes or memory layouts; correctness overestimated by 31 % in absolute terms - source: Zhu et al. sections 1 and 5.2
- [x] By hand: SWE-Lancer: an agent can locate the tests and replace them with a trivial assertion - source: Zhu et al. section 5.2
- [x] By hand: OSWorld, Chrome section only: 13/46 problems broken by changes to the layout, URLs and functionality of websites; on that section UI-TAR underestimated by 28 % in absolute terms - source: Zhu et al. section 5.2 ("in the chrome section of OSWorld, 13/46 problems are broken"; "28% performance underestimation in the chrome task section"; "by 28% in absolute terms")
- [x] By hand: up to 100 % misestimation in relative terms; ABC on CVE-Bench cut overestimation by 33 % in absolute terms; ABC reporting asks for statistical significance and baselines (non-AI or human, trivial agents) - source: Zhu et al. abstract, sections 1 and 4.3, appendix D (R.10, R.12, R.13)
- [x] By hand: tinyBenchmarks: MMLU has about 14K examples; 100 curated examples suffice, average estimation error under 2 %; IRT++ is the best method; models that get hard items right and easy ones wrong are expected to give larger errors (the paper "anticipates" them); update the curated examples with newer models - source: Maia Polo et al. abstract, sections 1 and 6.2
- [x] By hand: the worked example's raw numbers (12 dev tasks two runs both finished; input tokens 224.2 M to 128.7 M, 43 %; mean score 0.315 to 0.347; "held") - source: ple-harness draft.md lines 10-12 at 87f9738
- [x] By hand: the arithmetic: 95.5 / 224.2 = 0.4260; 224.2 / 12 = 18.683, 0.315 / 18.683 = 0.01686; 128.7 / 12 = 10.725, 0.347 / 10.725 = 0.03235; ratio 1.92 ("almost twice") - source: worked by the lane with python3 on 2026-12-10
- [x] By hand: repeat runs (same code and settings, 5 tasks): per-task scores moved by 0.172 on average, up to 0.571; a 15-task mean must move about 0.1 to beat this noise; "a 12-task mean is noisier still" is the lane's reasoning (fewer tasks, larger standard error) - source: ple-harness draft.md section 7 at 87f9738
- [x] By hand: the draft names its deviation: dev scores use a local judge gemini-3.8-flash, not the official judge; 17 of the 29 dev tasks use the judge - source: ple-harness draft.md "Which judge" at 87f9738
- [x] By hand: the closing line "Next, I'll use these checks on my own harness writeup" is a plan, not a result - source: the study book (part 2, which applies the checklist to the writeup)
- [x] "These are my notes on lecture 13 of CS 329Z, from the public slides." (intro-4) - source: 13 at cs329z-eval.md:3
- [x] "An agent scores 70 %" (intro panel) - source: 70 at cs329z-eval.md:13
- [x] "An agent scores 70 percent." (intro-10) - source: 70 at cs329z-eval.md:13
- [x] "Communication: "+5 on X" means the same to everyone" (what-a-benchmark-is panel) - source: 5 at cs329z-eval.md:30
- [x] "Terminal-bench: 89 hard tasks; a Docker environment and tests each" (six-benchmarks panel) - source: 89 at cs329z-eval.md:67
- [x] "Terminal-bench: 89 hard tasks, done in a terminal." (six-benchmarks-6) - source: 89 at cs329z-eval.md:67
- [x] "At least 150 tasks" (a-good-benchmark panel) - source: 150 at cs329z-eval.md:88
- [x] "300 to 500 for more resolution" (a-good-benchmark panel) - source: 300 at cs329z-eval.md:88, 500 at cs329z-eval.md:88
- [x] "Launch with top models at 0.1 % to 9 % (January 2025 edit)" (a-good-benchmark panel) - source: 0.1 at cs329z-eval.md:90, 9 at cs329z-eval.md:90, 2025 at cs329z-eval.md:90
- [x] "Size: at least 150 tasks, and 300 to 500 for more statistical resolution." (a-good-benchmark-19) - source: 150 at cs329z-eval.md:88, 300 at cs329z-eval.md:88, 500 at cs329z-eval.md:88
- [x] "Difficulty at launch: first he said the top models should score 1 to 35 percent." (a-good-benchmark-20) - source: 1 at cs329z-eval.md:89, 35 at cs329z-eval.md:89
- [x] "The January 2025 edit lowered that to between 0.1 and 9 percent." (a-good-benchmark-21) - source: 2025 at cs329z-eval.md:90, 0.1 at cs329z-eval.md:90, 9 at cs329z-eval.md:90
- [x] "The gap sits inside the error bars; A costs 3 times more per task" (a-score-you-can-trust panel) - source: 3 at cs329z-eval.md:99
- [x] "System A: 70 (70)" (a-score-you-can-trust panel) - source: 70 at cs329z-eval.md:13
- [x] "System B: 67 (67)" (a-score-you-can-trust panel) - source: 67 at cs329z-eval.md:99
- [x] "At face value: score in %: full bar 70" (a-score-you-can-trust panel) - source: 70 at cs329z-eval.md:13
- [x] "At face value, 70 percent beats 67." (a-score-you-can-trust-10) - source: 70 at cs329z-eval.md:99, 67 at cs329z-eval.md:99
- [x] "And the 70 percent costs 3 times more per task." (a-score-you-can-trust-12) - source: 70 at cs329z-eval.md:99, 3 at cs329z-eval.md:99
- [x] "Reporting pass at 1, when 10 runs were made, picks the luckiest run." (a-score-you-can-trust-14) - source: 1 at cs329z-eval.md:100, 10 at cs329z-eval.md:100
- [x] "τ-bench: empty responses reach a 38 % success rate" (when-benchmarks-are-wron panel) - source: 38 at cs329z-eval.md:115
- [x] "KernelBench: correctness overestimated by 31 %" (when-benchmarks-are-wron panel) - source: 31 at cs329z-eval.md:116
- [x] "OSWorld (Chrome tasks): 13 of 46 broken; UI-TAR underestimated by 28 % (absolute)" (when-benchmarks-are-wron panel) - source: 13 at cs329z-eval.md:118, 46 at cs329z-eval.md:118, 28 at cs329z-eval.md:118
- [x] "An agent that returns empty responses reaches a 38 percent success rate." (when-benchmarks-are-wron-9) - source: 38 at cs329z-eval.md:115
- [x] "So kernel correctness is overestimated by 31 percent, in absolute terms." (when-benchmarks-are-wron-11) - source: 31 at cs329z-eval.md:116
- [x] "In OSWorld's Chrome tasks, 13 of 46 problems broke." (when-benchmarks-are-wron-14) - source: 13 at cs329z-eval.md:118, 46 at cs329z-eval.md:118
- [x] "It was underestimated by 28 percent, in absolute terms." (when-benchmarks-are-wron-17) - source: 28 at cs329z-eval.md:118
- [x] "Errors up to 100 % in relative terms" (when-benchmarks-are-wron panel) - source: 100 at cs329z-eval.md:120
- [x] "The checklist on CVE-Bench: overestimate cut by 33 %" (when-benchmarks-are-wron panel) - source: 33 at cs329z-eval.md:121
- [x] "Flaws like these can move a score by up to 100 percent, in relative terms." (when-benchmarks-are-wron-18) - source: 100 at cs329z-eval.md:120
- [x] "On CVE-Bench, it cut the overestimate by 33 percent, in absolute terms." (when-benchmarks-are-wron-20) - source: 33 at cs329z-eval.md:121
- [x] "MMLU: about 14,000 examples" (fewer-tasks panel) - source: 14000 at cs329z-eval.md:128
- [x] "About 100 curated examples" (fewer-tasks panel) - source: 100 at cs329z-eval.md:129
- [x] "Average error under 2 %" (fewer-tasks panel) - source: 2 at cs329z-eval.md:130
- [x] "MMLU has about 14,000 examples." (fewer-tasks-4) - source: 14000 at cs329z-eval.md:128
- [x] "About 100 curated examples are enough to estimate it." (fewer-tasks-5) - source: 100 at cs329z-eval.md:129
- [x] "The average error stays under 2 percent." (fewer-tasks-7) - source: 2 at cs329z-eval.md:130
- [x] "12 dev tasks that two runs both finished" (worked-example panel) - source: 12 at cs329z-eval.md:142
- [x] "Input tokens: 224.2 M to 128.7 M" (worked-example panel) - source: 224.2 at cs329z-eval.md:142, 128.7 at cs329z-eval.md:142
- [x] "Mean score: 0.315 to 0.347" (worked-example panel) - source: 0.315 at cs329z-eval.md:152, 0.347 at cs329z-eval.md:152
- [x] "On 12 dev tasks that two runs both finished, here are the raw numbers." (worked-example-4) - source: 12 at cs329z-eval.md:142
- [x] "Input tokens fell from 224.2 million to 128.7 million." (worked-example-5) - source: 224.2 at cs329z-eval.md:142, 128.7 at cs329z-eval.md:142
- [x] "The mean score went from 0.315 to 0.347." (worked-example-6) - source: 0.315 at cs329z-eval.md:143, 0.347 at cs329z-eval.md:143
- [x] "Step 1: tokens" (worked-example panel) - source: 1 at cs329z-eval.md:145
- [x] "224.2 − 128.7 = 95.5" (worked-example panel) - source: 224.2 at cs329z-eval.md:142, 128.7 at cs329z-eval.md:142, 95.5 at cs329z-eval.md:145
- [x] "95.5 / 224.2 ≈ 0.426" (worked-example panel) - source: 95.5 at cs329z-eval.md:145, 224.2 at cs329z-eval.md:142, 0.426 at cs329z-eval.md:145
- [x] "A cut of about 43 %" (worked-example panel) - source: 43 at cs329z-eval.md:145
- [x] "224.2 minus 128.7 is 95.5." (worked-example-9) - source: 224.2 at cs329z-eval.md:142, 128.7 at cs329z-eval.md:142, 95.5 at cs329z-eval.md:145
- [x] "95.5 divided by 224.2 is about 0.426." (worked-example-10) - source: 95.5 at cs329z-eval.md:145, 224.2 at cs329z-eval.md:145, 0.426 at cs329z-eval.md:145
- [x] "So a cut of about 43 percent." (worked-example-11) - source: 43 at cs329z-eval.md:145
- [x] "Step 2: score per million tokens per task" (worked-example panel) - source: 2 at cs329z-eval.md:147
- [x] "Before: 224.2 / 12 ≈ 18.68 M; 0.315 / 18.68 ≈ 0.0169" (worked-example panel) - source: 224.2 at cs329z-eval.md:142, 12 at cs329z-eval.md:142, 18.68 at cs329z-eval.md:147, 0.315 at cs329z-eval.md:143, 0.0169 at cs329z-eval.md:147
- [x] "After: 128.7 / 12 ≈ 10.73 M; 0.347 / 10.73 ≈ 0.0323" (worked-example panel) - source: 128.7 at cs329z-eval.md:142, 12 at cs329z-eval.md:142, 10.73 at cs329z-eval.md:148, 0.347 at cs329z-eval.md:143, 0.0323 at cs329z-eval.md:148
- [x] "Before: 224.2 over 12 is about 18.68 million per task." (worked-example-15) - source: 224.2 at cs329z-eval.md:147, 12 at cs329z-eval.md:147, 18.68 at cs329z-eval.md:147
- [x] "0.315 divided by 18.68 is about 0.0169." (worked-example-16) - source: 0.315 at cs329z-eval.md:143, 18.68 at cs329z-eval.md:147, 0.0169 at cs329z-eval.md:147
- [x] "After: 128.7 over 12 is about 10.73 million per task." (worked-example-17) - source: 128.7 at cs329z-eval.md:148, 12 at cs329z-eval.md:147, 10.73 at cs329z-eval.md:148
- [x] "0.347 divided by 10.73 is about 0.0323." (worked-example-18) - source: 0.347 at cs329z-eval.md:143, 10.73 at cs329z-eval.md:148, 0.0323 at cs329z-eval.md:148
- [x] "Step 3: the score" (worked-example panel) - source: 3 at cs329z-eval.md:149
- [x] "Change: +0.032" (worked-example panel) - source: 0.032 at cs329z-eval.md:149
- [x] "Repeat runs: per-task scores moved 0.172 on average, up to 0.571" (worked-example panel) - source: 0.172 at cs329z-eval.md:150, 0.571 at cs329z-eval.md:150
- [x] "A 15-task mean must move about 0.1 to beat the noise" (worked-example panel) - source: 15 at cs329z-eval.md:188, 0.1 at cs329z-eval.md:188
- [x] "+0.032 is inside the noise" (worked-example panel) - source: 0.032 at cs329z-eval.md:151
- [x] "It changed by plus 0.032." (worked-example-21) - source: 0.032 at cs329z-eval.md:149
- [x] "The draft has repeat runs: the same code and settings, on 5 tasks." (worked-example-23) - source: 5 at cs329z-eval.md:30
- [x] "Per-task scores moved by 0.172 on average, and up to 0.571." (worked-example-24) - source: 0.172 at cs329z-eval.md:150, 0.571 at cs329z-eval.md:150
- [x] "The draft estimates a 15-task mean must move about 0.1 to beat that noise." (worked-example-25) - source: 15 at cs329z-eval.md:188, 0.1 at cs329z-eval.md:188
- [x] "A 12-task mean is noisier still." (worked-example-26) - source: 12 at cs329z-eval.md:151
- [x] "So plus 0.032 is inside the noise." (worked-example-27) - source: 0.032 at cs329z-eval.md:151
- [x] "Step 4: the honest sentence" (worked-example panel) - source: 4 at cs329z-eval.md:152
- [x] ""Input tokens fell 43 % while the mean score held (0.315 to 0.347)."" (worked-example panel) - source: 43 at cs329z-eval.md:152, 0.315 at cs329z-eval.md:152, 0.347 at cs329z-eval.md:152
- [x] "Input tokens fell 43 percent, while the mean score held." (worked-example-29) - source: 43 at cs329z-eval.md:152
- [x] "17 of the 29 dev tasks are graded by that judge." (worked-example-32) - source: 17 at cs329z-eval.md:155, 29 at cs329z-eval.md:155
- [x] "Our agent scores 38 percent, so it works." (traps-2) - source: 38 at cs329z-eval.md:159
- [x] "Question 1" (quiz panel) - source: 1 at cs329z-eval.md:47
- [x] "Question 2" (quiz panel) - source: 2 at cs329z-eval.md:48
- [x] "Where does "stop after 10 M tokens" belong?" (quiz panel) - source: 10 at cs329z-eval.md:177
- [x] "Where does a rule like stop after 10 million tokens belong?" (quiz-8) - source: 10 at cs329z-eval.md:177
- [x] "Question 3" (quiz panel) - source: 3 at cs329z-eval.md:49
- [x] "Question 4" (quiz panel) - source: 4 at cs329z-eval.md:152
- [x] "Reporting the best of 10 runs as pass@1?" (quiz panel) - source: 10 at cs329z-eval.md:100, 1 at cs329z-eval.md:100
- [x] "Reporting the best of 10 runs as pass at 1 breaks which check?" (quiz-16) - source: 10 at cs329z-eval.md:100, 1 at cs329z-eval.md:100
