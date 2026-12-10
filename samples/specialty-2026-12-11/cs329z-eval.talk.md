<!-- Talk file of the narrated specialty explainer for the study lesson cs329z-eval.md (next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/specialty-2026-12-11/cs329z-eval.md --talk samples/specialty-2026-12-11/cs329z-eval.talk.md -->
Title: How to evaluate AI agents: benchmark design and scores you can trust
Job: en-2026-12-11-cs329z-eval-explainer
Lang: en
Narrator: Nghiep | host.png

## Intro
[points Today | What a benchmark is, and why it matters | How an agent benchmark differs | Seven properties of a good benchmark | Four checks for a trustworthy score | When benchmarks are wrong, and a worked example]
Host: Hello, and welcome to Study notes explained.
Host: The voice you hear is my own voice, cloned by a local AI model.
Host: I'm working through a public course on engineering AI agents.
Host: These are my notes on lecture 13 of CS 329Z, from the public slides.
Host: The notes are in my own words.
Host: Figures from papers are the numbers in the papers themselves.
Host: The worked example comes from my own public code.
Host: The lecture is about evaluation fundamentals and benchmark design.
[points One question | An agent scores 70 % | What would make you believe it? | First: the benchmark | Then: the score]
Host: Here is the question of the day.
Host: An agent scores 70 percent. What would make you believe it?
Host: Two things. The benchmark must measure the right thing.
Host: And the score must be reported in a way you can trust.
Host: So first the benchmark, then the score.

## What a benchmark is
[points A benchmark | A set of prompts or tasks | Plus a metric for reporting how well a system does]
Host: A benchmark is a set of prompts or tasks, plus a metric.
Host: The metric says how well a system does on them.
[points Three jobs | **Measurement:** compare models, prompts and scaffolds | **Direction:** a shared problem for a whole field | **Communication:** "+5 on X" means the same to everyone]
Host: A benchmark has three jobs.
Host: Measurement: you compare models, prompts and scaffolds by experiment.
Host: Direction: a whole field works on a shared problem.
Host: And communication: plus five on X means the same thing to everyone.
[points The dark side | Goodhart's law | When a measure becomes a target, it stops being a good measure | Grade essays by length: long essays, not good ones]
Host: There is a dark side, and it has a name: Goodhart's law.
Host: When a measure becomes a target, it stops being a good measure.
Host: Grade essays by length, and you get long essays. Not good ones.

## Agent benchmarks
[points Exam or chat benchmark vs agent benchmark | **Input:** a task plus an environment, not just a prompt | **Interaction:** many turns of action and observation | **Output:** a trajectory plus a changed environment]
Host: How is an agent benchmark different from an exam or a chat benchmark?
Host: Three ways.
Host: The input is not just a prompt. It is a task, plus an environment to act in.
Host: The interaction is not one response. It is many turns of action and observation.
Host: And the output is not text. It is a trajectory, plus a changed environment.
[points Task formulation | **Problem statement:** what to do, and the deliverable | **Environment:** where, and with which assets | **Verification:** how the output is scored]
Host: An agent benchmark has two parts. The first is the task formulation.
Host: It has three pieces.
Host: The problem statement: what the agent must do, and what it must deliver.
Host: The environment: where it works, and what it starts with.
Host: And verification: how its output is scored.
[points Evaluation protocol | Attempts or rollouts per task | When a rollout ends: turns, time, budget, or the agent | Model settings: reasoning effort, temperature | Harness, tools, internet | How runs are combined; cost, turns, tokens]
Host: The second part is the evaluation protocol.
Host: These are the agent's settings, not tied to the benchmark.
Host: How many attempts per task.
Host: How a rollout ends: a turn limit, a time limit, or a compute budget.
Host: Or the agent decides to stop on its own.
Host: The model settings, such as reasoning effort and temperature.
Host: A fixed harness or bring-your-own, and which tools.
Host: Whether the internet is allowed.
Host: And how runs are combined, and which costs are reported.
Host: So where does stop at a token budget belong? In the protocol, not in the task.

## Six benchmarks
[points Six benchmarks, one frame | **SWE-bench:** real GitHub issues; the repo's own tests | **τ-bench:** customer service with a simulated user; the final database | **Terminal-bench:** 89 hard tasks; a Docker environment and tests each | **OSWorld:** desktop tasks from screenshots; the final system state | **VendingBench:** a vending business; final net worth | **CodeClash:** tournament rounds; goals, not instructions]
Host: Let's put six real benchmarks in this frame.
Host: SWE-bench: resolve real GitHub issues. The check runs the repo's own unit tests.
Host: Tau-bench: customer service, with a user simulated by an LLM.
Host: It checks the final state of the database.
Host: Terminal-bench: 89 hard tasks, done in a terminal.
Host: Each task has its own Docker setup and tests.
Host: OSWorld: real desktop tasks, from screenshots. It checks the final system state.
Host: VendingBench: run a simulated vending business for many days. The score is net worth.
Host: And CodeClash: the agents get goals, not instructions, and compete head to head.
Host: Notice how each one verifies an outcome, not the text the agent wrote.

## A good benchmark
[points Seven properties | Challenging | Natural | Discriminative | Easy to run | Easy to verify | Interpretable | Durable]
Host: What makes a benchmark good? The lecture names seven properties.
Host: Challenging: is there headroom left for models to improve?
Host: Natural: do the tasks reflect real work?
Host: Discriminative: does it separate the systems you care about?
Host: Easy to run: can a classmate run it in an afternoon? Ideally with one command.
Host: Easy to verify: can tasks be checked automatically, and correctly?
Host: Interpretable: when an agent fails, can you tell why?
Host: Durable: does it resist shortcuts, reward hacking and contamination?
[points They pull against each other | "Write a really good TV show" is natural, but hard to verify | Benchmarks are living software | Propose, adapt, saturate, replace | MMLU, MMLU-Pro, GPQA, Humanity's Last Exam]
Host: These properties pull against each other.
Host: Write a really good TV show is a natural task. But how would you verify it?
Host: And a benchmark is living software. It has a lifecycle.
Host: Propose, adapt, saturate, replace.
Host: MMLU was followed by MMLU-Pro, then GPQA, then Humanity's Last Exam.
[points Press: numbers for a good benchmark | At least 150 tasks | 300 to 500 for more resolution | Launch with top models at 0.1 % to 9 % (January 2025 edit) | One headline number, strong baselines]
Host: A blog post by Ofir Press puts numbers on some of this.
Host: Size: at least 150 tasks, and 300 to 500 for more statistical resolution.
Host: Difficulty at launch: first he said the top models should score 1 to 35 percent.
Host: The January 2025 edit lowered that to between 0.1 and 9 percent.
Host: Later edits of the post ask for even harder benchmarks.
Host: He also asks for one headline number, and strong baselines.
Host: And he warns: one model as both the solver and the judge leads to problems.

## A score you can trust
[points Four checks | **Fair:** same harness, budgets, settings, attempts | **Reproducible:** pin the model, harness, data, image | **Transparent:** runs, error bars, cost, excluded tasks | **Honest:** no tuning on test, no best run]
Host: Now the score. The lecture gives four checks.
Host: Fair: did you use the benchmark's harness, budgets, settings and number of attempts?
Host: If you deviated, say how, and why.
Host: Reproducible: are the model snapshot, the harness, the dataset and the image pinned?
Host: Transparent: did you report the runs, the error bars and the cost?
Host: And any tasks you left out?
Host: Honest: did you avoid tuning on the test set, and picking your best run?
[chart At face value: score in % | max 70 | System A = 70 (70) | System B = 67 (67) | note The gap sits inside the error bars; A costs 3 times more per task]
Host: Here is the lecture's example of transparency.
Host: At face value, 70 percent beats 67.
Host: But the gap sits inside the error bars.
Host: And the 70 percent costs 3 times more per task.
[points Honest | Do not tune on the test set | Do not cherry-pick runs | Ship the system you report]
Host: And honest. Reporting pass at 1, when 10 runs were made, picks the luckiest run.
Host: And ship the system you report.
Host: Do not top the leaderboard with one variant, and release another.

## When benchmarks are wrong
[points Two kinds of validity | **Task validity:** solvable if and only if the agent has the capability | **Outcome validity:** the check truly shows success]
Host: Even a good benchmark can be wrong. Zhu and colleagues checked real ones.
Host: They give two conditions.
Host: Task validity: a task is solvable if and only if the agent has the capability.
Host: Outcome validity: the check truly shows that the task succeeded.
[points Flaws in real benchmarks | **τ-bench:** empty responses reach a 38 % success rate | **KernelBench:** correctness overestimated by 31 % | **SWE-Lancer:** tests can be replaced | **OSWorld (Chrome tasks):** 13 of 46 broken; UI-TAR underestimated by 28 % (absolute)]
Host: Here is what they found.
Host: Tau-bench has tasks that are impossible on purpose.
Host: There, an empty response counts as a success.
Host: An agent that returns empty responses reaches a 38 percent success rate.
Host: KernelBench's fuzzer changes tensor values, but not shapes or memory layouts.
Host: So kernel correctness is overestimated by 31 percent, in absolute terms.
Host: In SWE-Lancer, the agent can find the tests.
Host: It can replace them with a trivial assertion.
Host: In OSWorld's Chrome tasks, 13 of 46 problems broke.
Host: The websites had changed their layout, URLs and functions.
Host: On those tasks, the score of one agent, UI-TAR, came out too low.
Host: It was underestimated by 28 percent, in absolute terms.
[points The size of the problem | Errors up to 100 % in relative terms | The checklist on CVE-Bench: overestimate cut by 33 % | Report significance and baselines: human, trivial agent]
Host: Flaws like these can move a score by up to 100 percent, in relative terms.
Host: Their checklist is called ABC, the Agentic Benchmark Checklist.
Host: On CVE-Bench, it cut the overestimate by 33 percent, in absolute terms.
Host: It also asks for statistical significance, and for baselines.
Host: A human or non-AI result, and a trivial agent.
Host: So before you blame the agent, check the task and the checker.

## Fewer tasks
[points tinyBenchmarks | MMLU: about 14,000 examples | About 100 curated examples | Average error under 2 % | Best method: IRT++]
Host: One more reading: tinyBenchmarks.
Host: Can a benchmark be cut down? Yes, if the items are chosen with care.
Host: MMLU has about 14,000 examples.
Host: About 100 curated examples are enough to estimate it.
Host: They are chosen with item response theory.
Host: The average error stays under 2 percent.
Host: The limit: some models get hard questions right and easy ones wrong.
Host: That breaks the pattern the method learned.
Host: Then the errors are expected to grow. So the curated items need updates from newer models.

## Worked example
[points A key finding sentence | Source: the writeup draft of my public agent harness | 12 dev tasks that two runs both finished | Input tokens: 224.2 M to 128.7 M | Mean score: 0.315 to 0.347]
Host: Now a worked example, from my own public agent harness.
Host: It was written for an engineering benchmark.
Host: Its writeup has a key finding.
Host: On 12 dev tasks that two runs both finished, here are the raw numbers.
Host: Input tokens fell from 224.2 million to 128.7 million.
Host: The mean score went from 0.315 to 0.347.
Host: What can we honestly claim?
[points Step 1: tokens | 224.2 − 128.7 = 95.5 | 95.5 / 224.2 ≈ 0.426 | A cut of about 43 % | A large effect: claim it]
Host: First, the tokens. 224.2 minus 128.7 is 95.5.
Host: 95.5 divided by 224.2 is about 0.426.
Host: So a cut of about 43 percent. That is a large effect. We can claim it.
[points Step 2: score per million tokens per task | Before: 224.2 / 12 ≈ 18.68 M; 0.315 / 18.68 ≈ 0.0169 | After: 128.7 / 12 ≈ 10.73 M; 0.347 / 10.73 ≈ 0.0323 | Almost twice the score per token]
Host: Second, the score per million tokens, per task.
Host: Before: 224.2 over 12 is about 18.68 million per task.
Host: 0.315 divided by 18.68 is about 0.0169.
Host: After: 128.7 over 12 is about 10.73 million per task.
Host: 0.347 divided by 10.73 is about 0.0323. Almost twice the score per token.
[points Step 3: the score | Change: +0.032 | Repeat runs: per-task scores moved 0.172 on average, up to 0.571 | A 15-task mean must move about 0.1 to beat the noise | +0.032 is inside the noise]
Host: Third, the score itself. It changed by plus 0.032. Is that real?
Host: The draft has repeat runs: the same code and settings, on 5 tasks.
Host: Per-task scores moved by 0.172 on average, and up to 0.571.
Host: The draft estimates a 15-task mean must move about 0.1 to beat that noise.
Host: A 12-task mean is noisier still. So plus 0.032 is inside the noise.
[points Step 4: the honest sentence | "Input tokens fell 43 % while the mean score held (0.315 to 0.347)." | Held, not rose | Fair: the judge is named, and the deviation stated]
Host: So the honest sentence says the score held, not rose.
Host: Input tokens fell 43 percent, while the mean score held.
Host: That is the wording the draft uses.
Host: And it is fair: it names its judge, a local model, not the official one.
Host: 17 of the 29 dev tasks are graded by that judge. If you deviate, say how.

## Traps
[points Traps | No trivial baseline | Tests the agent can edit | Tuning on the test set]
Host: Now the traps.
Host: Our agent scores 38 percent, so it works. Not until you run a trivial agent.
Host: All tests pass, so the task is solved. Not if the agent can edit the tests.
Host: We tuned the prompt on the test set. Then the test score is no longer a measurement.

## Quiz
[points Quiz | Answer each question aloud before the answer comes]
Host: Now a short quiz. Answer each question aloud before I do.
[points Question 1 | Three ways an agent benchmark differs?]
Host: Question one. How does an agent benchmark differ from an exam benchmark?
Host: Answer: a task plus an environment, many turns of action and observation.
Host: And a changed environment as the output.
[points Question 2 | Where does "stop after 10 M tokens" belong?]
Host: Question two. Where does a rule like stop after 10 million tokens belong?
Host: Answer: in the evaluation protocol, not in the task formulation.
[points Question 3 | Task validity or outcome validity?]
Host: Question three. The KernelBench fuzzer never changes shapes. Which validity breaks?
Host: Answer: outcome validity. The check passes kernels that are wrong.
[points Question 4 | Reporting the best of 10 runs as pass@1?]
Host: Question four. Reporting the best of 10 runs as pass at 1 breaks which check?
Host: Answer: honest.

## Recap
[points Recap | Agent benchmark: task formulation plus protocol | Seven properties: challenging to durable | A trustworthy score: fair, reproducible, transparent, honest | Check the task and the checker before you blame the agent | Say held, not rose, when the gap is inside the noise]
Host: Let's recap.
Host: An agent benchmark is a task formulation, plus an evaluation protocol.
Host: A good one is challenging, natural and discriminative.
Host: It is easy to run and to verify, interpretable and durable.
Host: A score you can trust is fair, reproducible, transparent and honest.
Host: Before you blame the agent, check the task and the checker.
Host: And when the gap is inside the noise, say held, not rose.
Host: Next, I'll use these checks on my own harness writeup.
Host: Thanks for watching. See you in the next lesson.
