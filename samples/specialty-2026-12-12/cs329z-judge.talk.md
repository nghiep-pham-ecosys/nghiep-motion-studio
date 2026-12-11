<!-- Talk file of the narrated specialty explainer for the study lesson cs329z-judge.md (next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/specialty-2026-12-12/cs329z-judge.md --talk samples/specialty-2026-12-12/cs329z-judge.talk.md -->
Title: LLM as a judge: how to design it, where it is biased, and how to check it
Job: en-2026-12-12-cs329z-judge-explainer
Lang: en
Narrator: Nghiep | host.png

## Intro
[points Today | Three kinds of grader | Four ways to ask a judge | Five design rules | How well judges agree with people | Biases, fixes, and a worked example]
Host: Hello, and welcome to Study notes explained.
Host: The voice you hear is my own voice, cloned by a local AI model.
Host: I'm working through a public course on engineering AI agents, CS 329Z.
Host: These are my notes on its lecture about LLM judges, from the public slides.
Host: The notes are in my own words.
Host: Figures from papers are the papers' own numbers.
Host: Where a figure comes from the lecture slides, I say so.
[points One question | A language model grades your agent | Why should you believe the grade? | First: design | Then: trust]
Host: Here is the question of the day.
Host: When a language model grades your agent, why should you believe the grade?
Host: First, design: which grader to use, and how to ask a judge.
Host: Then, trust: how well judges agree with people, and which biases they have.

## Three kinds of grader
[points Three kinds of grader | **Code:** cheap, fast, reliable; little nuance | **Human:** the gold standard; slow and expensive | **LM judge:** fast and flexible; biased and needs calibration]
Host: There are three kinds of grader.
Host: Code checks are cheap, fast and reliable. But they see little nuance.
Host: Human graders are the gold standard for open-ended work.
Host: But they are expensive, slow and hard to rerun.
Host: And two raters can disagree, so they must report their agreement.
Host: A language model judge is fast and flexible, and it sees nuance.
Host: The slides say it scales like code and judges like a human.
Host: But it inherits problems of both.
[points Why code is not enough | **Prescriptive:** the solution must have the checked function | **Static:** tests do not change once written | **Reductive:** what the tests miss passes by default]
Host: Why not use code for everything? Code checks exactly what it checks.
Host: It is prescriptive: if a function is checked, the solution must have it.
Host: It is static: the tests never change once they are written.
Host: And it is reductive: whatever the tests do not cover passes by default.
[points Combine them | All must pass | A weighted sum over a threshold | People spot-check the judge | Code where possible, a judge where necessary, people with care]
Host: Graders can be combined. All must pass, or a weighted sum must reach a threshold.
Host: Or people spot-check the judge, to keep it in line.
Host: Anthropic's advice follows the same order.
Host: Code where possible, a judge where necessary, and people with care.

## Four ways to ask
[points Four ways to ask a judge | **Reference-based:** does it match the gold answer? | **Rubric:** rate it from 1 to 10 | **Pairwise:** which of two is better? | **Assertions:** is this statement about the output true?]
Host: How do you ask a judge? There are four common formats.
Host: Reference-based: does this answer match the gold answer?
Host: A rubric: rate this answer from 1 to 10.
Host: Pairwise: which of these two answers is better?
Host: And assertions: is this statement about the output true?
[points Trade-offs from the MT-Bench paper | Pairwise: the pairs grow quadratically with the models | Pointwise: may miss subtle differences | Pointwise: scores can shift with a new judge model | Math: give the judge a reference]
Host: The MT-Bench paper names the trade-offs.
Host: Pairwise does not scale well. The pairs grow quadratically with the models.
Host: Pointwise scores may miss subtle differences between two answers.
Host: And they can shift more when you change the judge model.
Host: For math, give the judge a reference answer. We will see why.

## Five design rules
[points Five rules from Anthropic | Grade the outcome, not the path | Give partial credit | Let the judge answer Unknown | One isolated judge per dimension | Calibrate against human experts]
Host: Anthropic's guide on agent evals adds five design rules.
Host: One: grade the outcome, not the path.
Host: Agents find valid approaches the designer did not expect.
Host: So checking an exact sequence of tool calls is brittle.
Host: Two: give partial credit when a task has several parts.
Host: Three: give the judge a way out.
Host: Tell it to answer Unknown when it lacks the information.
Host: Then it does not make up a verdict.
Host: Four: one judge per dimension.
Host: Write a clear rubric for each dimension, and grade each with its own judge.
Host: Five: calibrate against human experts, until their grades rarely diverge.
Host: After that, occasional human review is enough.
[points A strict grader is not a safe grader | CORE-Bench: Opus 4.5 first scored 42 % | "96.12" failed where "96.124991…" was expected | Plus unclear specs and tasks that could not be reproduced | After fixes and a less constrained scaffold: 95 %]
Host: A grader can also be wrong in the strict direction.
Host: Anthropic reports that Opus 4.5 first scored 42 percent on CORE-Bench.
Host: Then a researcher found several issues.
Host: An answer of 96.12 failed, because the grader expected 96.124991.
Host: Some task specs were ambiguous. Some tasks could not be reproduced exactly.
Host: Then the bugs were fixed, and a less constrained scaffold was used.
Host: The score jumped to 95 percent.
Host: So read the failures before you trust the number.

## Agreement with people
[points How well judges agree with people | **MT-Bench:** GPT-4 over 80 %, the human-human level | **WebVoyager:** GPT-4V 85.3 %, kappa 0.70 | **Agent-as-a-Judge:** about 90 %, against about 70 % for an LLM judge (lecture slides)]
Host: Now trust. How well do judges agree with people?
Host: In MT-Bench, GPT-4 agreed with people over 80 percent of the time.
Host: That is the level at which humans agree with each other.
Host: Without ties, GPT-4 agreed with the experts 85 percent of the time.
Host: The experts agreed with each other 81 percent of the time.
[points Close calls are harder | GPT-4 and human agreement by model pair | 70 % when the two models are close | Nearly 100 % when the gap is large]
Host: But agreement depends on the pair.
Host: It rises from 70 percent to nearly 100 as the gap between the two models grows.
Host: Close calls are where judges and people part ways.
[points WebVoyager | GPT-4V judges web-agent screenshots | 85.3 % agreement on 300 tasks | Cohen's kappa 0.70 | Human annotators: Fleiss kappa 0.7 before discussion]
Host: WebVoyager is a web agent. Its paper used GPT-4V to judge runs from screenshots.
Host: It agreed with people 85.3 percent of the time, on 300 tasks.
Host: The paper also reports Cohen's kappa: 0.70.
Host: Kappa corrects for the agreement you would get by chance.
Host: The human annotators reached a kappa of 0.7 among themselves, before discussion.
Host: So this judge sits at the human level.
[points Agent-as-a-Judge | DevAI: 55 tasks with 365 requirements | The judge agent locates, reads and searches the files | About 90 % agreement with experts against about 70 % for an LLM judge (lecture slides) | 97.72 % less time and 97.64 % less cost than three experts]
Host: Agent-as-a-Judge goes one step further. The judge is itself an agent.
Host: It was tested on DevAI: 55 development tasks with 365 requirements.
Host: The judge can locate, read and search the files the agent produced.
Host: The lecture slides put its agreement with experts at about 90 percent.
Host: And a plain LLM judge at only about 70 percent.
Host: And it took 97.72 percent less time than a panel of three human experts.
Host: So compare a judge with people, and with how well people agree.

## Biases
[points Four measured biases (MT-Bench) | **Position:** GPT-4 consistent in only 65 % | **Verbosity:** the attack fooled two judges 91.3 %; GPT-4 8.7 % | **Self-enhancement:** +10 % for GPT-4; +25 % for Claude-v1 | **Math:** a wrong answer accepted 14 of 20 times]
Host: The MT-Bench paper measured four biases.
Host: Position: swap the order of two similar answers.
Host: GPT-4 gave the same verdict in only 65 percent of cases.
Host: Verbosity: the paper padded 23 answers with a rephrased copy of their own list.
Host: That fooled Claude-v1 and GPT-3.5 91.3 percent of the time.
Host: GPT-4 was fooled only 8.7 percent of the time.
Host: Self-enhancement: GPT-4 gave itself a 10 percent higher win rate.
Host: Claude-v1 gave itself a 25 percent higher win rate.
Host: But the authors are careful: the data is limited, so they cannot say it is real.
Host: Still, it is a reason to name your judge in every report.
Host: And math: 10 questions, asked in both orders, make 20 judgments.
Host: GPT-4 accepted a wrong answer 14 of 20 times.
[points The fixes | **Position:** ask in both orders; a split is a tie | **Few-shot:** 65 % to 77.5 %, at 4 times the cost | **Math:** chain-of-thought 6 of 20; a reference 3 of 20]
Host: Now the fixes the paper tests.
Host: For position, call the judge twice, with the answers swapped.
Host: An answer wins only if it wins in both orders. Otherwise it is a tie.
Host: Few-shot examples raised GPT-4's consistency from 65 to 77.5 percent.
Host: But the longer prompt cost 4 times more.
Host: And consistency is not the same as accuracy.
Host: For math, chain-of-thought cut the failures to 6 of 20.
Host: A reference answer cut them to 3 of 20.
[points They lean one way | Position, length and self-preference push in one direction | More examples do not cancel them out]
Host: The slides add a warning.
Host: These biases always lean the same way. More examples do not cancel them out.

## Fixing the judge
[points Length-Controlled AlpacaEval | A regression predicts the judge's preference from the length difference | Then: what if both answers had the same length? | Harder to game with verbosity | Spearman with Chatbot Arena: 0.94 to 0.98]
Host: Can you remove a bias after the fact? Length-Controlled AlpacaEval does.
Host: A regression predicts the judge's preference from the length difference.
Host: Then it asks: what would the judge prefer if both had the same length?
Host: The metric becomes much harder to game with verbosity.
Host: And its Spearman correlation with Chatbot Arena rises from 0.94 to 0.98.
[points AutoMetrics | Fewer than 100 human feedback points | 48 existing metrics plus generated judge criteria | A regression picks and weights them | Kendall correlation up to 33.4 % better than an LLM judge (5 tasks)]
Host: AutoMetrics builds a judge for a new task from fewer than 100 human labels.
Host: It starts from 48 existing metrics, plus judge criteria it writes itself.
Host: A regression picks and weights them, to match the human signal.
Host: Across 5 tasks, it improves Kendall correlation by up to 33.4 percent.
Host: That is against a plain LLM judge. It can also serve as a proxy reward.
Host: So a small set of human labels is enough to check a judge.

## Worked example
[points Agreement beyond chance | Cohen's kappa = (p_o − p_e) / (1 − p_e) | p_o: the observed agreement | p_e: the agreement expected by chance | A made-up toy set of 20 runs]
Host: Now a worked example: agreement beyond chance, with Cohen's kappa.
Host: The numbers are a made-up toy set, not a real study.
Host: Kappa compares the observed agreement with the agreement expected by chance.
Host: It is 1 for full agreement, and 0 when it is no better than chance.
[points Case A: a useful judge | Person pass and judge pass: 9 | Person pass and judge fail: 1 | Person fail and judge pass: 3 | Person fail and judge fail: 7]
Host: Case A. A person and a judge each grade the same 20 agent runs.
Host: Both say pass on 9 runs, and both say fail on 7.
Host: On the other 4, they disagree.
[points Case A: kappa | Observed: 16 / 20 = 0.80 | Person passes 0.5; judge passes 0.6 | Chance: 0.5 × 0.6 + 0.5 × 0.4 = 0.50 | Kappa: 0.30 / 0.50 = 0.60]
Host: They agree on 16 of 20 runs, so the observed agreement is 0.80.
Host: The person passes half the runs, 0.5. The judge passes 0.6.
Host: Both say pass by chance with 0.5 times 0.6, which is 0.30.
Host: Both say fail with 0.5 times 0.4, which is 0.20. So chance is 0.50.
Host: Kappa is 0.80 minus 0.50, over 1 minus 0.50. That is 0.60.
[points Case B: a lazy judge | The person passes 18 of 20 | The judge passes all 20 | Observed: 0.90 | Chance: 0.9 × 1.0 + 0.1 × 0.0 = 0.90 | Kappa: 0]
Host: Case B. The person passes 18 of the 20 runs. The judge passes all 20.
Host: They agree on the 18 passes, so the observed agreement is 0.90.
Host: Chance is 0.9 times 1.0, plus 0.1 times 0.0. That is also 0.90.
Host: So kappa is 0.
[points The lesson | Raw agreement: lazy judge 90 % beats useful judge 80 % | Kappa: 0 against 0.60 | A judge that never fails is not a judge]
Host: The lazy judge has the higher raw agreement, 90 percent against 80.
Host: And it has no skill at all. It never fails a run.
Host: Kappa shows that. The raw agreement hides it.
Host: So report kappa next to raw agreement, and look at the fail column.

## Traps
[points Traps | 90 % agreement when 90 % of runs pass | One pairwise call per pair | One judge for every dimension | Bias that averages out]
Host: Now the traps.
Host: The judge agrees with people 90 percent of the time. Check it against chance.
Host: When 90 percent of runs pass, a judge that passes everything agrees that often.
Host: We asked the pairwise judge once per pair. Then position bias is in your result.
Host: One judge grades correctness, tone and safety in one call. Split it.
Host: Bias will average out over more samples. It will not. It leans one way.

## Quiz
[points Quiz | Answer each question aloud before the answer comes]
Host: Now a short quiz. Answer each question aloud before I do.
[points Question 1 | Which code-grader weakness lets untested errors pass?]
Host: Question one. Which weakness of code graders lets untested errors pass?
Host: Answer: reductive. Whatever the tests do not cover passes by default.
[points Question 2 | How do you remove position bias?]
Host: Question two. How does the MT-Bench paper remove position bias?
Host: Answer: ask twice with the answers swapped. A split is a tie.
[points Question 3 | 18 of 20 pass; the judge passes all 20: kappa?]
Host: Question three. A person passes 18 of 20 runs. A judge passes all 20.
Host: What is the kappa?
Host: Answer: 0. The raw agreement is 90 percent, but it is no better than chance.
[points Question 4 | Why may the judge answer Unknown?]
Host: Question four. Why does Anthropic let the judge answer Unknown?
Host: Answer: to give it a way out, so it does not make up a verdict.

## Recap
[points Recap | Code where possible; a judge where necessary; people to check it | Ask in both orders; give a reference; one judge per dimension | Compare with people, and with how well people agree | Report kappa next to raw agreement]
Host: Let's recap.
Host: Use code where you can, a judge where you must, and people to check the judge.
Host: Ask in both orders, give a reference answer, and use one judge per dimension.
Host: Let the judge say Unknown, and read the failures before you trust a number.
Host: Compare a judge with people, and with how well people agree with each other.
Host: And report kappa next to raw agreement.
Host: Thanks for watching. See you in the next lesson.
