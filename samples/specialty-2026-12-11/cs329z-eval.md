# Lesson 2026-12-11: Agent evaluation fundamentals and benchmark design

Track: self-study of the public course CS 329Z "Engineering AI Agents" (Stanford), lecture 13, "Evaluation
Fundamentals & Benchmark Design". These are my own notes in my own words, checked against the public slides and the
readings they name; nothing here is copied from the course.
Slides: https://web.stanford.edu/class/cs329z/slides/lecture13.pdf

Readings: Zhu et al., "Establishing Best Practices for Building Rigorous Agentic Benchmarks",
https://arxiv.org/abs/2507.02825 · Press, "How to Build Good Language Modeling Benchmarks",
https://ofir.io/How-to-Build-Good-Language-Modeling-Benchmarks/ · Maia Polo et al., "tinyBenchmarks: evaluating
LLMs with fewer examples", https://arxiv.org/abs/2402.14992

The question of the lesson: **when an agent scores 70 %, what would make you believe it?** The first half is about the
benchmark: what an agent benchmark is made of, and what makes one good. The second half is about the score: what
makes a reported number trustworthy, and how real benchmarks went wrong.

All sources were read on 2026-12-10. Figures from papers are the numbers in the papers themselves (abstract or the
section named).

## Concept

### What a benchmark is, and why it matters

A benchmark is a set of prompts or tasks plus a metric for reporting how well a system does. It has three jobs:

| Job | What it gives |
| --- | --- |
| **Measurement** | a way to compare models, prompts and scaffolds by experiment |
| **Direction** | a shared problem that a whole field works on |
| **Communication** | a common language: "+5 on X" means the same thing to everyone |

The dark side is Goodhart's law: when a measure becomes a target, it stops being a good measure. Grade essays by
length, and you get long essays, not good ones.

**A benchmark is tasks plus a metric. Once people optimize for it, watch for gaming.**

### How an agent benchmark differs

| | Exam or chat benchmark | Agent benchmark |
| --- | --- | --- |
| Input | a prompt | a task plus an environment to act in |
| Interaction | one response | many turns of action and observation |
| Output | text | a trajectory plus a changed environment |

An agent benchmark has two parts. The **task formulation** says what is to be solved:

1. **Problem statement:** what the agent is asked to do, and what deliverable it must produce.
2. **Environment:** where it works, and what assets it starts with.
3. **Verification:** how its output is scored.

The **evaluation protocol** holds the agent-specific settings that are not tied to the benchmark:

- how many attempts or rollouts per task;
- how a rollout ends: a maximum number of turns, wall-clock time, a compute budget, or the agent's own choice;
- the model settings, such as reasoning effort and temperature;
- a fixed harness or bring-your-own, which tools, and whether the internet is allowed;
- how runs are combined, and which dimensions are reported: cost, turns, tokens.

**A stopping rule such as "stop at a token budget" belongs to the protocol, not to the task.**

### Six benchmarks, one frame

| Benchmark | Task | Verification |
| --- | --- | --- |
| SWE-bench | resolve real GitHub issues in Python repos | run the repo's own unit tests |
| τ-bench | customer service under domain policies, with an LLM-simulated user | the final database state |
| Terminal-bench | 89 hard tasks done in a terminal | each task has its own Docker environment and tests |
| OSWorld | real desktop tasks across apps, from screenshots | the final system state |
| VendingBench | run a simulated vending-machine business over many days | final net worth |
| CodeClash | improve a codebase across tournament rounds | head-to-head play; the agent gets goals, not instructions |

### Seven properties of a good benchmark

| Property | The check question |
| --- | --- |
| **Challenging** | Is there headroom left for models to improve? |
| **Natural** | Do the tasks reflect real work? |
| **Discriminative** | Does it separate the systems you care about? |
| **Easy to run** | Can a classmate run it in an afternoon? Ideally one command. |
| **Easy to verify** | Can tasks be checked automatically, and correctly? |
| **Interpretable** | When an agent fails, can you tell why? |
| **Durable** | Does it resist shortcuts, reward hacking and contamination? |

The properties pull against each other: a natural task such as "write a really good TV show" is hard to verify. And
a benchmark is living software. It follows a lifecycle: propose, adapt, saturate, replace. MMLU was followed by
MMLU-Pro, then GPQA, then Humanity's Last Exam.

Press adds numbers to two of these. On size: at least 150 tasks, and 300 to 500 for more statistical resolution. On
difficulty at launch: his first advice was that the top models should score between 1 % and 35 %; the January
2025 edit lowered it to between 0.1 % and 9 %, and later edits ask for even harder benchmarks. He also asks for one
headline number, strong baselines, and care with an LM grader: one model as both solver and judge leads to problems.

### What makes a score trustworthy: four checks

| Check | The question | A failure |
| --- | --- | --- |
| **Fair** | Did you use the benchmark's harness, budgets, settings, attempts and internet access? If not, did you say how and why? | a leaderboard number from a bigger budget |
| **Reproducible** | Are the model snapshot, harness, dataset and image versions pinned and recorded? | "latest" model, unpinned image |
| **Transparent** | Did you report runs, error bars, cost and any excluded tasks? | 70 % beats 67 %, but the gap is inside the error bars and the 70 % costs 3 times more per task |
| **Honest** | Did you avoid tuning on the test set and picking your best run? Is the system you report the one you release? | reporting pass@1 when 10 runs were made, which picks the luckiest run |

**Fair, Reproducible, Transparent, Honest. And ship the system you report.**

### When benchmarks are wrong: the Agentic Benchmark Checklist

Zhu et al. give two conditions for a rigorous agent evaluation:

- **Task validity:** a task is solvable if and only if the agent has the target capability.
- **Outcome validity:** the evaluation result, such as tests or checks, truly shows that the task succeeded.

Flaws they found in real benchmarks:

| Benchmark | The flaw | The effect |
| --- | --- | --- |
| τ-bench | impossible tasks count an empty response as a success | an agent that returns empty responses reaches a 38 % success rate |
| KernelBench | the fuzzer changes tensor values, not shapes or memory layouts | kernel correctness overestimated by 31 % (absolute) |
| SWE-Lancer | the agent can find the tests and replace them with a trivial assertion | a pass that proves nothing |
| OSWorld (Chrome tasks) | 13 of 46 problems broke because websites changed | on those tasks, UI-TAR's performance underestimated by 28 % (absolute) |

Such flaws can move a measured score by up to 100 % in relative terms. Applied to CVE-Bench, their checklist (ABC)
cut the overestimate by 33 % in absolute terms. Its reporting part asks for statistical significance and for
baselines: human or non-AI results, and trivial agents.

**Before you blame the agent, check the task and the checker.**

### Fewer tasks, chosen well

tinyBenchmarks shows that a benchmark can be cut down if the items are chosen with care. MMLU has about 14,000
examples. With about 100 curated examples, chosen with item response theory (the best method is IRT++), the average
estimation error stays under 2 %. The limit: a model that gets hard questions right while missing easy ones breaks the
pattern the method learned, so the authors expect larger errors. They advise updating the curated examples with data
from newer models.

**A small, well-chosen set can compare versions. It cannot stand in for the full benchmark forever.**

## Worked example

A "key finding" sentence, checked for Transparent and Fair. Source: the writeup draft of the public agent harness
ple-harness, written for an engineering benchmark, at commit `87f9738`,
https://github.com/nghiep-pham-ecosys/ple-harness/blob/87f9738552eb0da1fbd7441d7b99a39601e0f0bf/docs/writeup/draft.md

Raw numbers, on the 12 dev tasks that two runs both finished: input tokens fell from 224.2 M to 128.7 M, and the mean
score went from 0.315 to 0.347.

1. **Tokens:** (224.2 − 128.7) / 224.2 = 95.5 / 224.2 ≈ 0.426, so a cut of about 43 %. A large effect: it can be
   claimed.
2. **Score per million tokens per task:** 224.2 / 12 ≈ 18.68 M per task, and 0.315 / 18.68 ≈ 0.0169. Then
   128.7 / 12 ≈ 10.73 M per task, and 0.347 / 10.73 ≈ 0.0323. Almost twice the score per token.
3. **The score:** the change is +0.032. Is it real? The draft's limits section has repeat runs: the same code and
   settings on 5 tasks moved per-task scores by 0.172 on average, up to 0.571. It estimates that a 15-task mean must
   move about 0.1 to beat this noise. A 12-task mean is noisier still. So +0.032 is inside the noise.
4. **The honest sentence:** "Input tokens fell 43 % while the mean score held (0.315 to 0.347)." It says "held", not
   "rose". The draft uses this wording.
5. **Fair:** the draft states its deviation up front. Dev scores use a local judge, gemini-3.8-flash, not the
   official judge, and 17 of the 29 dev tasks are judge-graded. That is the Fair rule: if you deviate, say how.

## Edge cases

- "Our agent scores 38 %, so it works." Not until you run a trivial agent: on τ-bench, an agent that returned empty
  responses already reached 38 %. Always report a trivial baseline.
- "All tests pass, so the task is solved." Not if the agent can edit the tests. Keep the checker out of the agent's
  reach.
- "We ran it 10 times and report pass@1 of the best run." That is cherry-picking. Report every run, or the mean with
  an error bar.
- "Our new prompt is better: 0.347 against 0.315." Only if the gap is larger than the repeat-run noise. Otherwise
  write "held".
- "Let the same LM solve the task and grade it." Press warns that this leads to problems; a judge may favour its own
  style. Prefer automatic checks, and name the judge.
- "We tuned the prompt on the test set." Then the test score is no longer a measurement. Tune on a dev set.
- "A tiny benchmark of 100 items is enough forever." It drifts as models change: update the items.

## Quiz

1. Name the three ways an agent benchmark differs from an exam or chat benchmark.
   Answer: The input is a task plus an environment; the interaction is many turns of action and observation; the
   output is a trajectory plus a changed environment.
2. What are the three parts of a task formulation, and where does "stop after 10 M tokens" belong?
   Answer: Problem statement, environment, verification. A stopping rule belongs to the evaluation protocol.
3. What is the difference between task validity and outcome validity? Give one example of each.
   Answer: Task validity: the task is solvable only with the target capability; τ-bench's impossible tasks, where an
   empty response counts as a success, break it. Outcome validity: the check really shows success; the KernelBench fuzzer that never
   changes shapes breaks it.
4. Name the four checks of a trustworthy score. Which one forbids reporting the best of 10 runs as pass@1?
   Answer: Fair, Reproducible, Transparent, Honest. Picking the best run breaks Honest.
5. How many tasks does Press suggest, at least and ideally?
   Answer: At least 150, ideally 300 to 500.
6. In the worked example, why does the sentence say the score "held" and not "rose"?
   Answer: The change, +0.032, is smaller than the repeat-run noise; a 15-task mean must move about 0.1 to beat it.
