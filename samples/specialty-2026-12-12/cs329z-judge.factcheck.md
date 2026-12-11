# Fact check: LLM as a judge: how to design it, where it is biased, and how to check it

Reviewed-by: Pham Quoc Nghiep (approved in chat 2026-12-11; claims checked against sources by Claude Code)
Date: 2026-12-12
Narration: 8c15913780b7

Source: the study lesson cs329z-judge.md.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

DRAFT for Nghiep's review (written by the lane on 2026-12-10, narrated by the owner's clone): nothing below is
ticked yet, so the gate's fact-check fails until a person checks each claim, ticks it and writes their name after
`Reviewed-by:`. The lesson file is an English rewrite of the study-book section of 13/12 on CS 329Z (agents: LLM as a
judge and evaluation infrastructure), in my own words, with nothing personal. Nothing from the course is copied
verbatim. It does not repeat the 11/12 video (benchmark design and trustworthy scores): it covers judge design, bias
and agreement checks only. Left out: the study book's part 2 (applying the lecture to the author's own harness and
its judges, a plan the lane cannot check in a public source), pass@k and pass^k with its worked example (the
non-determinism part of the lecture, not judge design), the Anthropic Step 0-8 roadmap, the "Swiss cheese" layers,
G-Eval, Prometheus, the Autonomous Evaluation paper and AutoLibra (the study book could not open it). New in the lesson
file and NOT in the study book: the MT-Bench without-tie figures (85 % against 81 %) and the 70 % to nearly 100 %
range by model pair, the WebVoyager 300-task subset and human Fleiss kappa, the exact Agent-as-a-Judge savings from
the paper (97.72 % of the time, 97.64 % of the cost; the slides round them to about 97 %), the few-shot cost
(4 times), and the worked example (Cohen's kappa on a made-up toy set; the formula from Wikipedia). The study book's
worked example (pass@k) is replaced because the video is about agreement checks.

Every claim was checked on 2026-12-10 against these sources (fetched that day; the slide PDF text layer read with
pypdf, the figures were not seen):

- Slides (88 pages): https://web.stanford.edu/class/cs329z/slides/lecture15.pdf
- Anthropic, "Demystifying evals for AI agents": https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- Zheng et al., MT-Bench, HTML v4 (sections 3.1, 3.3, 3.4, 4.2 and appendix D): https://arxiv.org/abs/2306.05685
- He et al., WebVoyager, abstract and HTML v4 (Table 2 and its text): https://arxiv.org/abs/2401.13919
- Zhuge et al., Agent-as-a-Judge, abstract and HTML v2 (sections 1 and 4): https://arxiv.org/abs/2410.10934
- Dubois et al., Length-Controlled AlpacaEval, abstract: https://arxiv.org/abs/2404.04475
- Ryan et al., AutoMetrics, abstract: https://arxiv.org/abs/2512.17267
- Cohen's kappa: https://en.wikipedia.org/wiki/Cohen%27s_kappa

Not verified: the lecture video (the study book notes its YouTube title says "Lecture 13" while the slide file is
lecture15; the video names neither number). The slides' "LLMs Are Not Fair Evaluators" pages repeat the
Agent-as-a-Judge text (a slide error the study book also notes), so no position-bias number is taken from them; the
position numbers come from the MT-Bench paper.

- [x] By hand: three kinds of grader: code cheap, fast, reliable, low flexibility and nuance; human gold standard but expensive, slow, hard to rerun, two raters can disagree, report inter-annotator agreement; LM judge fast, flexible, nuance, non-deterministic, biased, needs calibration - source: slides p. 13, 17, 19, 22
- [x] By hand: code graders are prescriptive (the checked function must exist), static (tests do not evolve) and reductive (what tests do not cover passes) - source: slides p. 16
- [x] By hand: "scales like code, judges like human, but inherits problems of both"; favours positions, longer answers, its own style; only as good as its agreement with humans - source: slides p. 22
- [x] By hand: graders combine as all must pass, weighted (scores add up to a threshold) or humans spot-check the judge; deterministic where possible, LLM where necessary, humans judiciously - source: slides p. 23 and the Anthropic article ("We recommend choosing deterministic graders where possible, LLM graders where necessary ... and using human graders judiciously")
- [x] By hand: four judge formats: reference-based, rubric 1-10, pairwise, assertions - source: slides p. 20 (also the Anthropic article's model-based grader methods)
- [x] By hand: MT-Bench trade-offs: pairwise pairs grow quadratically; single-answer grading may miss subtle differences and fluctuate more if the judge model changes; reference-guided grading for math - source: MT-Bench section 3.1
- [x] By hand: Anthropic rules: grade what the agent produced, not the path (checking tool-call sequences is brittle); partial credit; return "Unknown" when lacking information to avoid hallucinations; structured rubric per dimension, each graded by an isolated judge; calibrate with human experts, then occasional human review - source: the Anthropic article (section on grader design)
- [x] By hand: CORE-Bench: Opus 4.5 initially scored 42 %; rigid grading penalized "96.12" when expecting "96.124991…", ambiguous task specs, stochastic tasks impossible to reproduce exactly; after fixing bugs and a less constrained scaffold, 95 % - source: the Anthropic article ("Opus 4.5 initially scored 42% on CORE-Bench ... jumped to 95%")
- [x] By hand: MT-Bench: GPT-4 agreement with humans over 80 %, the same level as human-human agreement; setup S2 without ties: GPT-4 and humans 85 %, humans among themselves 81 % - source: MT-Bench abstract and section 4.2 ("reaches 85%, which is even higher than the agreement among humans (81%)")
- [x] By hand: GPT-4 and human agreement rises from 70 % to nearly 100 % as the win-rate difference of the model pair grows - source: MT-Bench section 4.2 (Table 7 text)
- [x] By hand: WebVoyager is a web agent; its GPT-4V evaluator agrees with human judgment 85.3 %, kappa 0.70 (full trajectory), on a subset of 300 tasks; human annotators' Fleiss kappa 0.7 before any discussion - source: WebVoyager abstract, Table 2 and its text; slides p. 59
- [x] By hand: "Kappa corrects for the agreement you would get by chance" - source: https://en.wikipedia.org/wiki/Cohen%27s_kappa (p_e, "the hypothetical probability of chance agreement")
- [x] By hand: Agent-as-a-Judge: DevAI 55 tasks, 365 hierarchical requirements; the judge agent explores the workspace (locate, read, search); about 90 % agreement with human experts against about 70 % for LLM-as-a-Judge (the narration and both panels name the lecture slides as the source of these two figures); saves 97.72 % of the time and 97.64 % of the cost compared with three human experts - source: slides p. 65-66 ("~90% agreement with human experts vs. ~70% for LLM-as-a-Judge, at ~97% less time and cost than a panel of three experts") and Agent-as-a-Judge abstract and section 1 ("saves 97.72% of the time and 97.64% of the cost compared to involving three human experts")
- [x] By hand: the paper's exact alignment rates (Table 3: 83.88-92.07 % for Agent-as-a-Judge, 60.38-84.15 % for LLM-as-a-Judge, by agent and setting) are not used: the text pairs them in a way the lane could not match to one setting, so the video keeps the slides' rounded about 90 % and about 70 % - source: Agent-as-a-Judge section 4 and Table 3
- [x] By hand: position bias: GPT-4 (default prompt) consistent in 65.0 % of swaps; fix: call twice swapped, win only if preferred in both orders, inconsistent = tie; few-shot raised GPT-4 from 65.0 % to 77.5 %; longer prompts 4x more expensive; high consistency may not imply high accuracy - source: MT-Bench Table 2 and section 3.4
- [x] By hand: verbosity: "repetitive list" attack on 23 answers (a rephrased copy of the list inserted before the original); failure rate Claude-v1 91.3 %, GPT-3.5 91.3 %, GPT-4 8.7 % - source: MT-Bench section 3.3 and Table 3
- [x] By hand: self-enhancement: GPT-4 favours itself with a 10 % higher win rate, Claude-v1 25 %; limited data, cannot determine whether the bias exists - source: MT-Bench section 3.3
- [x] By hand: math: 10 math questions with positions swapped; failure (GPT-4 says an incorrect answer is correct) 14/20 default, 6/20 chain-of-thought, 3/20 reference-guided - source: MT-Bench Table 4 and section 3.4
- [x] By hand: position, length and self-preference lean the same way, so more examples do not cancel them - source: slides p. 82
- [x] By hand: Length-Controlled AlpacaEval: regression (a GLM) predicts the judge's preference from the length difference and other features, then predicts with zero length difference; harder to game with verbosity; Spearman with Chatbot Arena 0.94 to 0.98 - source: LC AlpacaEval abstract; slides p. 76-77
- [x] By hand: AutoMetrics: fewer than 100 feedback points; MetricBank of 48 metrics plus generated LLM-as-a-Judge criteria; composed by regression; across 5 tasks Kendall correlation up to 33.4 % better than LLM-as-a-Judge; usable as a proxy reward - source: AutoMetrics abstract; slides p. 80-81
- [x] By hand: Cohen's kappa = (p_o - p_e) / (1 - p_e); 1 for complete agreement, 0 for no agreement beyond chance - source: https://en.wikipedia.org/wiki/Cohen%27s_kappa
- [x] By hand: the worked example is a made-up toy set; arithmetic: Case A p_o 16/20 = 0.80, p_e 0.5 x 0.6 + 0.5 x 0.4 = 0.50, kappa 0.60; Case B p_o 0.90, p_e 0.9 x 1.0 + 0.1 x 0.0 = 0.90, kappa 0; "the other 4" = 1 + 3 - source: worked by the lane with python3 on 2026-12-10
- [x] By hand: the trap lines, the quiz answers and the recap restate the claims above (no new facts) - source: the claims above
- [x] By hand: "Figures from papers are the papers' own numbers. Where a figure comes from the lecture slides, I say so." (intro); the only slide figures said as such are the Agent-as-a-Judge about 90 % and about 70 % - source: slides p. 66 ("~90% agreement with human experts vs. ~70% for LLM-as-a-Judge")

- [x] "Rubric: rate it from 1 to 10" (four-ways-to-ask panel) - source: 1 at cs329z-judge.md:49, 10 at cs329z-judge.md:49
- [x] "A rubric: rate this answer from 1 to 10." (four-ways-to-ask-4) - source: 1 at cs329z-judge.md:49, 10 at cs329z-judge.md:49
- [x] "CORE-Bench: Opus 4.5 first scored 42 %" (five-design-rules panel) - source: 4.5 at cs329z-judge.md:70, 42 at cs329z-judge.md:70
- [x] ""96.12" failed where "96.124991…" was expected" (five-design-rules panel) - source: 96.12 at cs329z-judge.md:71, 96.124991 at cs329z-judge.md:71
- [x] "After fixes and a less constrained scaffold: 95 %" (five-design-rules panel) - source: 95 at cs329z-judge.md:73
- [x] "Anthropic reports that Opus 4.5 first scored 42 percent on CORE-Bench." (five-design-rules-14) - source: 4.5 at cs329z-judge.md:70, 42 at cs329z-judge.md:70
- [x] "An answer of 96.12 failed, because the grader expected 96.124991." (five-design-rules-16) - source: 96.12 at cs329z-judge.md:71, 96.124991 at cs329z-judge.md:71
- [x] "The score jumped to 95 percent." (five-design-rules-20) - source: 95 at cs329z-judge.md:73
- [x] "MT-Bench: GPT-4 over 80 %, the human-human level" (agreement-with-people panel) - source: 4 at cs329z-judge.md:81, 80 at cs329z-judge.md:81
- [x] "WebVoyager: GPT-4V 85.3 %, kappa 0.70" (agreement-with-people panel) - source: 85.3 at cs329z-judge.md:82, 0.70 at cs329z-judge.md:82
- [x] "Agent-as-a-Judge: about 90 %, against about 70 % for an LLM judge (lecture slides)" (agreement-with-people panel) - source: 90 at cs329z-judge.md:83, 70 at cs329z-judge.md:83
- [x] "In MT-Bench, GPT-4 agreed with people over 80 percent of the time." (agreement-with-people-3) - source: 4 at cs329z-judge.md:85, 80 at cs329z-judge.md:81
- [x] "Without ties, GPT-4 agreed with the experts 85 percent of the time." (agreement-with-people-5) - source: 4 at cs329z-judge.md:85, 85 at cs329z-judge.md:85
- [x] "The experts agreed with each other 81 percent of the time." (agreement-with-people-6) - source: 81 at cs329z-judge.md:85
- [x] "GPT-4 and human agreement by model pair" (agreement-with-people panel) - source: 4 at cs329z-judge.md:107
- [x] "70 % when the two models are close" (agreement-with-people panel) - source: 70 at cs329z-judge.md:86
- [x] "Nearly 100 % when the gap is large" (agreement-with-people panel) - source: 100 at cs329z-judge.md:86
- [x] "It rises from 70 percent to nearly 100 as the gap between the two models grows." (agreement-with-people-8) - source: 70 at cs329z-judge.md:86, 100 at cs329z-judge.md:86
- [x] "85.3 % agreement on 300 tasks" (agreement-with-people panel) - source: 85.3 at cs329z-judge.md:82, 300 at cs329z-judge.md:89
- [x] "Cohen's kappa 0.70" (agreement-with-people panel) - source: 0.70 at cs329z-judge.md:82
- [x] "Human annotators: Fleiss kappa 0.7 before discussion" (agreement-with-people panel) - source: 0.7 at cs329z-judge.md:90
- [x] "It agreed with people 85.3 percent of the time, on 300 tasks." (agreement-with-people-12) - source: 85.3 at cs329z-judge.md:82, 300 at cs329z-judge.md:89
- [x] "The paper also reports Cohen's kappa: 0.70." (agreement-with-people-13) - source: 0.70 at cs329z-judge.md:82
- [x] "The human annotators reached a kappa of 0.7 among themselves, before discussion." (agreement-with-people-15) - source: 0.7 at cs329z-judge.md:90
- [x] "DevAI: 55 tasks with 365 requirements" (agreement-with-people panel) - source: 55 at cs329z-judge.md:93, 365 at cs329z-judge.md:93
- [x] "About 90 % agreement with experts against about 70 % for an LLM judge (lecture slides)" (agreement-with-people panel) - source: 90 at cs329z-judge.md:83, 70 at cs329z-judge.md:83
- [x] "97.72 % less time and 97.64 % less cost than three experts" (agreement-with-people panel) - source: 97.72 at cs329z-judge.md:95, 97.64 at cs329z-judge.md:95
- [x] "It was tested on DevAI: 55 development tasks with 365 requirements." (agreement-with-people-19) - source: 55 at cs329z-judge.md:93, 365 at cs329z-judge.md:93
- [x] "The lecture slides put its agreement with experts at about 90 percent." (agreement-with-people-21) - source: 90 at cs329z-judge.md:94
- [x] "And a plain LLM judge at only about 70 percent." (agreement-with-people-22) - source: 70 at cs329z-judge.md:95
- [x] "And it took 97.72 percent less time than a panel of three human experts." (agreement-with-people-23) - source: 97.72 at cs329z-judge.md:95
- [x] "Position: GPT-4 consistent in only 65 %" (biases panel) - source: 4 at cs329z-judge.md:106, 65 at cs329z-judge.md:106
- [x] "Verbosity: the attack fooled two judges 91.3 %; GPT-4 8.7 %" (biases panel) - source: 91.3 at cs329z-judge.md:107, 4 at cs329z-judge.md:107, 8.7 at cs329z-judge.md:107
- [x] "Self-enhancement: +10 % for GPT-4; +25 % for Claude-v1" (biases panel) - source: 10 at cs329z-judge.md:108, 4 at cs329z-judge.md:108, 25 at cs329z-judge.md:108
- [x] "Math: a wrong answer accepted 14 of 20 times" (biases panel) - source: 14 at cs329z-judge.md:109, 20 at cs329z-judge.md:109
- [x] "GPT-4 gave the same verdict in only 65 percent of cases." (biases-3) - source: 4 at cs329z-judge.md:106, 65 at cs329z-judge.md:106
- [x] "Verbosity: the paper padded 23 answers with a rephrased copy of their own list." (biases-4) - source: 23 at cs329z-judge.md:107
- [x] "That fooled Claude-v1 and GPT-3.5 91.3 percent of the time." (biases-5) - source: 3.5 at cs329z-judge.md:107, 91.3 at cs329z-judge.md:107
- [x] "GPT-4 was fooled only 8.7 percent of the time." (biases-6) - source: 4 at cs329z-judge.md:107, 8.7 at cs329z-judge.md:107
- [x] "Self-enhancement: GPT-4 gave itself a 10 percent higher win rate." (biases-7) - source: 4 at cs329z-judge.md:108, 10 at cs329z-judge.md:108
- [x] "Claude-v1 gave itself a 25 percent higher win rate." (biases-8) - source: 25 at cs329z-judge.md:108
- [x] "And math: 10 questions, asked in both orders, make 20 judgments." (biases-11) - source: 10 at cs329z-judge.md:109, 20 at cs329z-judge.md:109
- [x] "GPT-4 accepted a wrong answer 14 of 20 times." (biases-12) - source: 4 at cs329z-judge.md:109, 14 at cs329z-judge.md:109, 20 at cs329z-judge.md:109
- [x] "Few-shot: 65 % to 77.5 %, at 4 times the cost" (biases panel) - source: 65 at cs329z-judge.md:114, 77.5 at cs329z-judge.md:114, 4 at cs329z-judge.md:114
- [x] "Math: chain-of-thought 6 of 20; a reference 3 of 20" (biases panel) - source: 6 at cs329z-judge.md:116, 20 at cs329z-judge.md:116, 3 at cs329z-judge.md:116
- [x] "Few-shot examples raised GPT-4's consistency from 65 to 77.5 percent." (biases-17) - source: 4 at cs329z-judge.md:114, 65 at cs329z-judge.md:114, 77.5 at cs329z-judge.md:114
- [x] "But the longer prompt cost 4 times more." (biases-18) - source: 4 at cs329z-judge.md:115
- [x] "For math, chain-of-thought cut the failures to 6 of 20." (biases-20) - source: 6 at cs329z-judge.md:116, 20 at cs329z-judge.md:116
- [x] "A reference answer cut them to 3 of 20." (biases-21) - source: 3 at cs329z-judge.md:116, 20 at cs329z-judge.md:116
- [x] "Spearman with Chatbot Arena: 0.94 to 0.98" (fixing-the-judge panel) - source: 0.94 at cs329z-judge.md:130, 0.98 at cs329z-judge.md:130
- [x] "And its Spearman correlation with Chatbot Arena rises from 0.94 to 0.98." (fixing-the-judge-6) - source: 0.94 at cs329z-judge.md:130, 0.98 at cs329z-judge.md:130
- [x] "Fewer than 100 human feedback points" (fixing-the-judge panel) - source: 100 at cs329z-judge.md:132
- [x] "48 existing metrics plus generated judge criteria" (fixing-the-judge panel) - source: 48 at cs329z-judge.md:132
- [x] "Kendall correlation up to 33.4 % better than an LLM judge (5 tasks)" (fixing-the-judge panel) - source: 33.4 at cs329z-judge.md:134, 5 at cs329z-judge.md:134
- [x] "AutoMetrics builds a judge for a new task from fewer than 100 human labels." (fixing-the-judge-7) - source: 100 at cs329z-judge.md:132
- [x] "It starts from 48 existing metrics, plus judge criteria it writes itself." (fixing-the-judge-8) - source: 48 at cs329z-judge.md:132
- [x] "Across 5 tasks, it improves Kendall correlation by up to 33.4 percent." (fixing-the-judge-10) - source: 5 at cs329z-judge.md:134, 33.4 at cs329z-judge.md:134
- [x] "Cohen's kappa = (p_o − p_e) / (1 − p_e)" (worked-example panel) - source: 1 at cs329z-judge.md:144
- [x] "A made-up toy set of 20 runs" (worked-example panel) - source: 20 at cs329z-judge.md:147
- [x] "It is 1 for full agreement, and 0 when it is no better than chance." (worked-example-4) - source: 1 at cs329z-judge.md:144, 0 at cs329z-judge.md:144
- [x] "Person pass and judge pass: 9" (worked-example panel) - source: 9 at cs329z-judge.md:151
- [x] "Person pass and judge fail: 1" (worked-example panel) - source: 1 at cs329z-judge.md:151
- [x] "Person fail and judge pass: 3" (worked-example panel) - source: 3 at cs329z-judge.md:152
- [x] "Person fail and judge fail: 7" (worked-example panel) - source: 7 at cs329z-judge.md:152
- [x] "Case A. A person and a judge each grade the same 20 agent runs." (worked-example-5) - source: 20 at cs329z-judge.md:147
- [x] "Both say pass on 9 runs, and both say fail on 7." (worked-example-6) - source: 9 at cs329z-judge.md:151, 7 at cs329z-judge.md:152
- [x] "On the other 4, they disagree." (worked-example-7) - source: 1 at cs329z-judge.md:151, 3 at cs329z-judge.md:152 (1 + 3)
- [x] "Observed: 16 / 20 = 0.80" (worked-example panel) - source: 16 at cs329z-judge.md:154, 20 at cs329z-judge.md:154, 0.80 at cs329z-judge.md:154
- [x] "Person passes 0.5; judge passes 0.6" (worked-example panel) - source: 0.5 at cs329z-judge.md:155, 0.6 at cs329z-judge.md:155
- [x] "Chance: 0.5 × 0.6 + 0.5 × 0.4 = 0.50" (worked-example panel) - source: 0.5 at cs329z-judge.md:155, 0.6 at cs329z-judge.md:155, 0.4 at cs329z-judge.md:156, 0.50 at cs329z-judge.md:155
- [x] "Kappa: 0.30 / 0.50 = 0.60" (worked-example panel) - source: 0.30 at cs329z-judge.md:157, 0.50 at cs329z-judge.md:157, 0.60 at cs329z-judge.md:157
- [x] "They agree on 16 of 20 runs, so the observed agreement is 0.80." (worked-example-8) - source: 16 at cs329z-judge.md:154, 20 at cs329z-judge.md:154, 0.80 at cs329z-judge.md:154
- [x] "The person passes half the runs, 0.5. The judge passes 0.6." (worked-example-9) - source: 0.5 at cs329z-judge.md:155, 0.6 at cs329z-judge.md:155
- [x] "Both say pass by chance with 0.5 times 0.6, which is 0.30." (worked-example-10) - source: 0.5 at cs329z-judge.md:155, 0.6 at cs329z-judge.md:155, 0.30 at cs329z-judge.md:156
- [x] "Both say fail with 0.5 times 0.4, which is 0.20." (worked-example-11) - source: 0.5 at cs329z-judge.md:156, 0.4 at cs329z-judge.md:156, 0.20 at cs329z-judge.md:156
- [x] "So chance is 0.50." (worked-example-12) - source: 0.50 at cs329z-judge.md:155
- [x] "Kappa is 0.80 minus 0.50, over 1 minus 0.50." (worked-example-13) - source: 0.80 at cs329z-judge.md:157, 0.50 at cs329z-judge.md:157, 1 at cs329z-judge.md:144
- [x] "That is 0.60." (worked-example-14) - source: 0.60 at cs329z-judge.md:157
- [x] "The person passes 18 of 20" (worked-example panel) - source: 18 at cs329z-judge.md:159, 20 at cs329z-judge.md:159
- [x] "The judge passes all 20" (worked-example panel) - source: 20 at cs329z-judge.md:159
- [x] "Observed: 0.90" (worked-example panel) - source: 0.90 at cs329z-judge.md:161
- [x] "Chance: 0.9 × 1.0 + 0.1 × 0.0 = 0.90" (worked-example panel) - source: 0.9 at cs329z-judge.md:162, 1.0 at cs329z-judge.md:144, 0.1 at cs329z-judge.md:162, 0.0 at cs329z-judge.md:144, 0.90 at cs329z-judge.md:162
- [x] "Kappa: 0" (worked-example panel) - source: 0 at cs329z-judge.md:144
- [x] "Case B. The person passes 18 of the 20 runs." (worked-example-15) - source: 18 at cs329z-judge.md:159, 20 at cs329z-judge.md:159
- [x] "The judge passes all 20." (worked-example-16) - source: 20 at cs329z-judge.md:159
- [x] "They agree on the 18 passes, so the observed agreement is 0.90." (worked-example-17) - source: 18 at cs329z-judge.md:161, 0.90 at cs329z-judge.md:161
- [x] "Chance is 0.9 times 1.0, plus 0.1 times 0.0. That is also 0.90." (worked-example-18) - source: 0.9 at cs329z-judge.md:162, 1.0 at cs329z-judge.md:144, 0.1 at cs329z-judge.md:162, 0.0 at cs329z-judge.md:144, 0.90 at cs329z-judge.md:162
- [x] "So kappa is 0." (worked-example-19) - source: 0 at cs329z-judge.md:144
- [x] "Raw agreement: lazy judge 90 % beats useful judge 80 %" (worked-example panel) - source: 90 at cs329z-judge.md:165, 80 at cs329z-judge.md:165
- [x] "Kappa: 0 against 0.60" (worked-example panel) - source: 0 at cs329z-judge.md:144, 0.60 at cs329z-judge.md:157
- [x] "The lazy judge has the higher raw agreement, 90 percent against 80." (worked-example-20) - source: 90 at cs329z-judge.md:165, 80 at cs329z-judge.md:165
- [x] "90 % agreement when 90 % of runs pass" (traps panel) - source: 90 at cs329z-judge.md:172
- [x] "The judge agrees with people 90 percent of the time." (traps-2) - source: 90 at cs329z-judge.md:172
- [x] "When 90 percent of runs pass, a judge that passes everything agrees that often." (traps-4) - source: 90 at cs329z-judge.md:172
- [x] "Question 1" (quiz panel) - source: 1 at cs329z-judge.md:49
- [x] "Question 2" (quiz panel) - source: 2 at cs329z-judge.md:62
- [x] "Question 3" (quiz panel) - source: 3 at cs329z-judge.md:63
- [x] "18 of 20 pass; the judge passes all 20: kappa?" (quiz panel) - source: 18 at cs329z-judge.md:192, 20 at cs329z-judge.md:192
- [x] "A person passes 18 of 20 runs." (quiz-12) - source: 18 at cs329z-judge.md:159, 20 at cs329z-judge.md:159
- [x] "A judge passes all 20." (quiz-13) - source: 20 at cs329z-judge.md:159
- [x] "Answer: 0. The raw agreement is 90 percent, but it is no better than chance." (quiz-15) - source: 0 at cs329z-judge.md:193, 90 at cs329z-judge.md:193
- [x] "Question 4" (quiz panel) - source: 4 at cs329z-judge.md:65
