# Lesson 2026-12-12: LLM as a judge: judge design, bias and agreement checks

Track: self-study of the public course CS 329Z "Engineering AI Agents" (Stanford), the lecture "LLM-as-Judge &
Evaluation Infrastructure" (slide file lecture15). These are my own notes in my own words, checked against the public
slides and the readings they name; nothing here is copied from the course.
Slides: https://web.stanford.edu/class/cs329z/slides/lecture15.pdf

Readings: Grace et al., "Demystifying evals for AI agents" (Anthropic),
https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents · Zheng et al., "Judging LLM-as-a-Judge with
MT-Bench and Chatbot Arena", https://arxiv.org/abs/2306.05685 · Ryan et al., "AutoMetrics",
https://arxiv.org/abs/2512.17267. The papers behind three slide results were also opened: WebVoyager
(https://arxiv.org/abs/2401.13919), Agent-as-a-Judge (https://arxiv.org/abs/2410.10934) and Length-Controlled
AlpacaEval (https://arxiv.org/abs/2404.04475).

The question of the lesson: **when a language model grades your agent, why should you believe the grade?** The
first half is about design: which grader to use, and how to ask a judge. The second half is about trust: how well
judges agree with people, which biases they have, and how to check a judge before you rely on it.

All sources were read on 2026-12-10. Figures from papers are the papers' own numbers, except where the lecture
slides are named as the source.

## Concept

### Three kinds of grader

| Grader | Strengths | Weaknesses |
| --- | --- | --- |
| **Code** | cheap, fast, reliable, scales | low flexibility and nuance; prescriptive, static, reductive |
| **Human** | the gold standard for open-ended work | expensive, slow, hard to rerun; two raters can disagree |
| **LM judge** | fast, flexible, scales, sees nuance | non-deterministic, biased, needs calibration |

Code checks capture exactly what they check and nothing more. They are *prescriptive* (if a function is checked, the
solution must have that function), *static* (tests do not change once written) and *reductive* (whatever the tests
do not cover passes by default). Human graders must report their inter-annotator agreement. An LM judge "scales like
code and judges like a human", but it inherits problems of both: the same input can get different verdicts, it
favours some positions, longer answers and its own style, and it is only as good as its agreement with people.

Graders can be combined: all must pass, a weighted sum that must reach a threshold, or humans who spot-check the
judge to keep it in line. Anthropic's advice is the same order: deterministic graders where possible, LLM graders
where necessary, human graders with care.

**Use code where you can, a judge where you must, and people to check the judge.**

### Four ways to ask a judge

| Format | The question to the judge |
| --- | --- |
| **Reference-based** | Does this answer match the gold answer? |
| **Rubric (pointwise)** | Rate this answer from 1 to 10. |
| **Pairwise** | Which of these two answers is better? |
| **Assertions** | Is this statement about the output true? |

The MT-Bench paper names the trade-offs. Pairwise does not scale well: the number of possible pairs grows
quadratically with the number of models. Pointwise scores may miss subtle differences between two answers, and
absolute scores can shift more than pairwise results when you change the judge model. For math, give the judge a
reference answer.

### Five design rules from Anthropic

1. **Grade the outcome, not the path.** Checking an exact sequence of tool calls is brittle: agents find valid
   approaches the designer did not expect.
2. **Give partial credit** when a task has several parts.
3. **Give the judge a way out:** tell it to answer "Unknown" when it lacks the information, so it does not make up a
   verdict.
4. **One judge per dimension:** a clear rubric for each dimension, each graded by its own isolated judge, not one
   judge for everything.
5. **Calibrate against human experts** until model and human grades rarely diverge; after that, occasional human
   review is enough.

A grader can also be wrong in the strict direction. Anthropic reports that Opus 4.5 first scored 42 % on CORE-Bench.
A researcher found rigid grading (an answer of "96.12" failed where "96.124991…" was expected), ambiguous task specs
and tasks that could not be reproduced exactly. After the bugs were fixed and a less constrained scaffold was used,
the score was 95 %.

**A strict grader is not a safe grader. Read the failures before you trust the number.**

### How well judges agree with people

| Study | The judge | Agreement with people |
| --- | --- | --- |
| MT-Bench | GPT-4 on chat answers | over 80 %, the level at which humans agree with each other |
| WebVoyager | GPT-4V on web-agent screenshots | 85.3 %, Cohen's kappa 0.70 |
| Agent-as-a-Judge | an agent that explores the workspace | about 90 %, against about 70 % for an LLM judge (lecture slides) |

In MT-Bench, without ties, GPT-4 agreed with the experts 85 % of the time, while humans agreed with each other 81 %
of the time. Agreement also depends on the pair: it rises from 70 % to nearly 100 % as the gap between the two models
grows. Close calls are where judges and people part ways.

WebVoyager reports agreement and kappa side by side, on 300 tasks. Kappa corrects for the agreement you would get by
chance, and the paper notes that the human annotators reached a Fleiss kappa of 0.7 among themselves before any
discussion. So the judge sits at the human level.

Agent-as-a-Judge tested this on DevAI: 55 AI development tasks with 365 requirements. The judge agent can locate,
read and search the files the agent produced. The lecture slides (p. 66) summarise it as about 90 % agreement with
human experts, against about 70 % for an LLM judge. The paper adds that it saves 97.72 % of the time and 97.64 % of
the cost of three human experts.

**Compare a judge with people, and compare it with how well people agree with each other.**

### Biases that were measured

All from the MT-Bench paper:

| Bias | The test | The result |
| --- | --- | --- |
| **Position** | swap the order of two similar answers | GPT-4 gave the same verdict in only 65 % of cases |
| **Verbosity** | the "repetitive list" attack on 23 answers | it fooled Claude-v1 and GPT-3.5 91.3 % of the time, GPT-4 8.7 % |
| **Self-enhancement** | win rates under each judge against humans | GPT-4 gave itself a 10 % higher win rate, Claude-v1 25 % |
| **Math grading** | 10 math questions, both orders (20 judgments) | GPT-4 accepted a wrong answer 14 of 20 times |

The fixes the paper tests:

- **Position:** call the judge twice with the answers swapped. An answer wins only if it wins in both orders; if the
  verdicts differ, call it a tie. Few-shot examples raised GPT-4's consistency from 65 % to 77.5 %, but the longer
  prompt cost 4 times more, and consistency is not the same as accuracy.
- **Math:** chain-of-thought cut the failures to 6 of 20; giving the judge a reference answer cut them to 3 of 20.
- **Self-enhancement:** the authors are careful. With limited data and small differences, they cannot say whether
  the bias is real. Still, it is a reason to name your judge in every report.

The slide's warning: position, length and self-preference are errors that always lean the same way. More examples
do not cancel them out.

**Swap the order, control the length, give a reference, and name the judge.**

### Removing a bias, and fitting a judge to people

**Length-Controlled AlpacaEval** removes a known bias after the fact. A regression predicts the judge's preference
from the length difference and other features. Then it asks the counterfactual question: what would the judge prefer
if both answers had the same length? The metric becomes much harder to game with verbosity, and its Spearman
correlation with Chatbot Arena rises from 0.94 to 0.98.

**AutoMetrics** builds a judge for a new task from fewer than 100 human feedback points. It takes 48 existing
metrics from its MetricBank plus LLM-judge criteria it writes itself, and a regression picks and weights them to
match the human signal. Across 5 tasks it improves Kendall correlation with human ratings by up to 33.4 % over a
plain LLM judge, and it can serve as a proxy reward.

**A small set of human labels is enough to check a judge, and sometimes to build one.**

## Worked example

Agreement beyond chance, with Cohen's kappa. The numbers are a made-up toy set, not a real study.

Kappa compares the observed agreement p_o with the agreement expected by chance p_e:
kappa = (p_o − p_e) / (1 − p_e). It is 1 for full agreement and 0 when the agreement is no better than chance.
Source of the formula: https://en.wikipedia.org/wiki/Cohen%27s_kappa

**Case A: a useful judge.** A person and a judge each grade the same 20 agent runs as pass or fail.

| | Judge: pass | Judge: fail |
| --- | --- | --- |
| **Person: pass** | 9 | 1 |
| **Person: fail** | 3 | 7 |

1. **Observed agreement:** they agree on 9 + 7 = 16 runs, so p_o = 16 / 20 = 0.80.
2. **Chance agreement:** the person passes 10 of 20 runs (0.5) and the judge passes 12 of 20 (0.6). Both say pass by
   chance with probability 0.5 × 0.6 = 0.30, and both say fail with 0.5 × 0.4 = 0.20. So p_e = 0.50.
3. **Kappa:** (0.80 − 0.50) / (1 − 0.50) = 0.30 / 0.50 = 0.60.

**Case B: a lazy judge.** The person passes 18 of the 20 runs. The judge passes all 20.

1. **Observed agreement:** they agree on the 18 passes, so p_o = 18 / 20 = 0.90.
2. **Chance agreement:** 0.9 × 1.0 + 0.1 × 0.0 = 0.90.
3. **Kappa:** (0.90 − 0.90) / (1 − 0.90) = 0.

The lazy judge has the higher raw agreement, 90 % against 80 %, and no skill at all. It never fails a run. Kappa
shows that; the raw agreement hides it.

**Report kappa next to raw agreement, and look at the fail column: a judge that never fails is not a judge.**

## Edge cases

- "The judge agrees with people 90 % of the time." Check it against chance. When 90 % of runs pass, a judge that
  passes everything also agrees 90 % of the time.
- "We asked the pairwise judge once per pair." Then position bias is in your result. Ask in both orders, and call a
  split a tie.
- "The longer answer won." Check whether length alone wins. Control for length, or test with a padded answer.
- "The judge said the math answer was right." Judges are misled by the answer they read. Give them a reference.
- "One judge grades correctness, tone and safety in one call." Split it: one isolated judge per dimension.
- "The judge must answer pass or fail." Let it answer "Unknown" when the evidence is missing.
- "Bias will average out over more samples." It will not: these biases lean one way.
- "Our score went up, so the agent improved." Maybe the grader was too strict before. Read the failures.

## Quiz

1. Name the three weaknesses of code graders on the slides. Which one makes untested errors pass?
   Answer: Prescriptive, static and reductive. Reductive: whatever the tests do not cover passes by default.
2. How does the MT-Bench paper remove position bias, and how consistent was GPT-4 before?
   Answer: Ask twice with the answers swapped; a win counts only if it wins in both orders, otherwise it is a tie.
   GPT-4 was consistent in 65 % of cases.
3. What happened to GPT-4's math-grading failures with a reference answer?
   Answer: They fell from 14 of 20 to 3 of 20.
4. A person passes 18 of 20 runs; a judge passes all 20. What are the raw agreement and Cohen's kappa?
   Answer: 90 % raw agreement, and a kappa of 0: no better than chance.
5. Why does Anthropic tell the judge it may answer "Unknown"?
   Answer: To give it a way out when it lacks the information, so it does not make up a verdict.
6. How did Length-Controlled AlpacaEval change the correlation with Chatbot Arena?
   Answer: The Spearman correlation rose from 0.94 to 0.98.
