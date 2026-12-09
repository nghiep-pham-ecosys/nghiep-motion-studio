# Fact check: AI agent design patterns explained: workflows, ReAct and context management

Reviewed-by: Pham Quoc Nghiep (batch approval in chat, 2026-12-09; claims checked against sources by Claude Code)
Date: 2026-12-09
Narration: c7c29cecb245

Source: the study lesson cs329z-agents.md.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

DRAFT for Nghiep's review (written by the lane on 2026-12-09; narrated by the owner's clone since S28): nothing is ticked, so the gate's fact check fails
until a person checks each claim, ticks it and writes their name after `Reviewed-by:`. The lesson file is an English
rewrite of the study-book section on CS 329Z lecture 6 (agents: design patterns, scaffolds and context management),
in my own words, with nothing personal. Nothing from the course is copied verbatim: the slides were read for their
claims, and every claim was checked on 2026-12-09 against the source named next to it:

- Slides (86 pages, text layer read; the figures were not): https://web.stanford.edu/class/cs329z/slides/lecture06.pdf
  workflow vs agent table (control flow in code or LLM; predictable vs adaptable; ticket example; real systems combine
  both), the five workflow patterns, the two evaluator-optimizer conditions plus "the generator can improve", ReAct
  fine-tuning note, Reflexion ("the LLM reflection helps, not just the past trajectories"), the self-reflection limit
  and CRITIC, CodeAct (higher success, fewer turns), ReWOO (fewer tokens) and LLMCompiler (parallel execution,
  replanning), the two context principles (focus, preserve continuity incl. the KV cache), the five context patterns
  (OpenHands event log, MemGPT offloading, compaction, observation masking for coding agents, isolation and progressive
  disclosure through skill files; "the strategies are all compatible"), and the Pi case study (four default tools;
  no subagents, permission checks, plan mode, to-do lists or background bash; ReAct loop on JSON tool calls; context
  as a tree; event log, skill files, compaction; same permissions as the process).
- Anthropic, Building effective agents: https://www.anthropic.com/engineering/building-effective-agents
  (definitions of workflows and agents; start with the simplest solution; higher costs and compounding errors; the
  five patterns, gates, routing easy questions to smaller cost-efficient models, sectioning and voting; tool
  definitions deserve as much prompt engineering attention; poka-yoke; always require absolute file paths).
- LangChain, Context engineering for agents (July 2, 2025): https://www.langchain.com/blog/context-engineering-for-agents
  (poisoning, distraction, confusion, clash; write, select, compress, isolate).
- ReAct abstract: https://arxiv.org/abs/2210.03629 (absolute success rate +34 % ALFWorld and +10 % WebShop over
  imitation and reinforcement learning methods; one or two in-context examples).
- Reflexion abstract: https://arxiv.org/abs/2303.11366 (linguistic feedback, episodic memory, no weight updates; 91 %
  pass@1 on HumanEval vs 80 % for GPT-4).
- CodeAct abstract: https://arxiv.org/abs/2402.01030 (executable Python code as the action space; JSON or text actions
  as the baseline; 17 LLMs; up to 20 % higher success rate).
- The worked example: ple-harness `serve.py` and `submission.yaml` at 87f9738 (public): `compact()` docstring
  (steps 1-4, notes call only when notes.md is empty, never repeated), `CUT_CHARS = 600`, `KEEP_RECENT_RESULTS = 12`,
  `COMPACT_AT_TOKENS: "90000"` and `COMPACT_TARGET_TOKENS: "60000"` in submission.yaml, `mcp_find` for large MCP tool
  sets, `read_doc` serves only the pages or lines asked for, `READ_DOC_CHARS = 20_000` per call
  (serve.py:170-179 and 3097-3104).

Changed from the study book: dropped the class date and slot, the interview note, the video (not watched, so not
checked), the lecturer's name (the slides list three names), the design-doc numbers marked *unverified* there
(cached share 53-63 % vs 79-89 %, W1-W3 figures) and the writeup plans (I3-I5, phase budgets, Figure 1). The
prefix-cache example keeps the study book's assumed numbers; its arithmetic was redone (60,000 + 19 × 1,500 = 88,500;
1,600,000 / 88,500 = 18.1). "Cached tokens are billed at a lower price" is general provider pricing, not from the
lecture.

Fixed on 2026-12-09 after the claim-by-claim check: the intro now says that every figure from a paper is
the number in its abstract and the harness numbers come from the public code; `read_doc` is described as serving
only the pages or lines the agent asks for (not "one page at a time"); and the assumed growth per call is about 1,500
tokens, the number the arithmetic already used (it said 1,000).

Claims without a number, to check by hand:

- [x] by hand: the workflow/agent definitions, the "start simple" advice, higher cost and compounding errors - source: the Anthropic article
- [x] by hand: the evaluator-optimizer conditions (clear feedback; an LLM can give it; the generator can improve) - source: slides p. 20
- [x] by hand: a model grading itself without outside feedback tends to get worse; Reflexion uses environment feedback; CRITIC gives the verifier tools - source: slides p. 41-42
- [x] by hand: focus the context / preserve continuity (incl. the KV cache) - source: slides p. 59
- [x] by hand: the four failure modes and the four strategy groups - source: the LangChain article
- [x] by hand: the five context patterns and their examples - source: slides p. 61-71
- [x] by hand: Pi: four default tools, the features it leaves out, the loop, the tree, the context mechanisms, no safety layer - source: slides p. 78-83
- [x] by hand: always require absolute paths (Anthropic's poka-yoke example) - source: the Anthropic article
- [x] by hand: the ple-harness compaction order and progressive disclosure (documents come back only in the pages or lines the agent asks for, at most 20,000 characters per call) - source: serve.py at 87f9738 (`compact()` docstring; `read_doc` at lines 170-179 and 3097-3104)
- [x] by hand: the narration is Nghiep's own voice cloned locally (Chatterbox, clone-en), as the intro says; ple-harness is called "my public agent harness" (the author's own public repository) - source: the job's video.json cast; https://github.com/nghiep-pham-ecosys/ple-harness
- [x] by hand: "every figure from a paper is the number in its abstract; the harness numbers come from my own public code" (intro): the ReAct, Reflexion and CodeAct figures are the ones in their abstracts; 600, 12, 90,000, 60,000 and 20,000 are in serve.py and submission.yaml at 87f9738 - source: https://arxiv.org/abs/2210.03629, https://arxiv.org/abs/2303.11366, https://arxiv.org/abs/2402.01030, https://github.com/nghiep-pham-ecosys/ple-harness/blob/87f9738552eb0da1fbd7441d7b99a39601e0f0bf/serve.py

- [x] "These are my notes on lecture 6 of CS 329Z, from the public slides." (intro-4) - source: 6 at cs329z-agents.md:3
- [x] "Over imitation and RL: +34% on ALFWorld, +10% on WebShop" (reasoning-and-acting panel) - source: 34 at cs329z-agents.md:52, 10 at cs329z-agents.md:53
- [x] "Its abstract reports absolute success-rate gains of 34% on ALFWorld." (reasoning-and-acting-4) - source: 34 at cs329z-agents.md:52
- [x] "And 10% on WebShop, over imitation and reinforcement learning methods." (reasoning-and-acting-5) - source: 10 at cs329z-agents.md:53
- [x] "91% pass@1 on HumanEval, GPT-4: 80%" (reasoning-and-acting panel) - source: 91 at cs329z-agents.md:56, 1 at cs329z-agents.md:56, 4 at cs329z-agents.md:56, 80 at cs329z-agents.md:56
- [x] "Its abstract reports 91% pass@1 on HumanEval, against 80% for GPT-4." (reasoning-and-acting-12) - source: 91 at cs329z-agents.md:56, 1 at cs329z-agents.md:56, 80 at cs329z-agents.md:56, 4 at cs329z-agents.md:56
- [x] "Up to 20% higher success, across 17 LLMs" (reasoning-and-acting panel) - source: 20 at cs329z-agents.md:61, 17 at cs329z-agents.md:61
- [x] "Its abstract reports up to 20% higher success rates, across 17 LLMs." (reasoning-and-acting-22) - source: 20 at cs329z-agents.md:61, 17 at cs329z-agents.md:61
- [x] "Mask old results over 600 characters" (a-real-harness panel) - source: 600 at cs329z-agents.md:114
- [x] "The submitted settings start at 90,000 tokens and cut to 60,000." (a-real-harness-4) - source: 90000 at cs329z-agents.md:111, 60000 at cs329z-agents.md:128
- [x] "Then it cuts old tool results longer than 600 characters." (a-real-harness-7) - source: 600 at cs329z-agents.md:114
- [x] "It keeps the 12 newest results." (a-real-harness-8) - source: 12 at cs329z-agents.md:114
- [x] "Each call returns at most 20,000 characters." (a-real-harness-15) - source: 20000 at cs329z-agents.md:120
- [x] "A prompt of 100,000 tokens" (why-cut-once panel) - source: 100000 at cs329z-agents.md:124
- [x] "A fixed start of 10,000" (why-cut-once panel) - source: 10000 at cs329z-agents.md:124
- [x] "Each call adds about 1,500" (why-cut-once panel) - source: 1500 at cs329z-agents.md:124
- [x] "A prompt of 100,000 tokens, with a fixed start of 10,000." (why-cut-once-4) - source: 100000 at cs329z-agents.md:124, 10000 at cs329z-agents.md:124
- [x] "Each call adds about 1,500, and the provider caches by prefix." (why-cut-once-5) - source: 1500 at cs329z-agents.md:124
- [x] "Uncached tokens over 20 calls" (why-cut-once panel) - source: 20 at cs329z-agents.md:130
- [x] "Cut every turn: about 20 × 80,000 = 1,600,000" (why-cut-once panel) - source: 20 at cs329z-agents.md:61, 80000 at cs329z-agents.md:127, 1600000 at cs329z-agents.md:127
- [x] "Cut once to 60,000: 60,000 + 19 × 1,500 = 88,500" (why-cut-once panel) - source: 60000 at cs329z-agents.md:128, 19 at cs329z-agents.md:128, 1500 at cs329z-agents.md:128, 88500 at cs329z-agents.md:129
- [x] "About 18 times fewer" (why-cut-once panel) - source: 18 at cs329z-agents.md:130
- [x] "Cut a little every turn, at about 20,000 tokens in." (why-cut-once-6) - source: 20000 at cs329z-agents.md:126
- [x] "Two calls in a row share only that first 20,000." (why-cut-once-7) - source: 20000 at cs329z-agents.md:126
- [x] "So each call misses the cache for about 80,000 tokens." (why-cut-once-8) - source: 80000 at cs329z-agents.md:127
- [x] "Over 20 calls, that is about 1,600,000." (why-cut-once-9) - source: 20 at cs329z-agents.md:127, 1600000 at cs329z-agents.md:127
- [x] "Now cut once to 60,000." (why-cut-once-10) - source: 60000 at cs329z-agents.md:128
- [x] "The first call misses 60,000." (why-cut-once-11) - source: 60000 at cs329z-agents.md:128
- [x] "The next 19 calls add about 1,500 new tokens each." (why-cut-once-12) - source: 19 at cs329z-agents.md:128, 1500 at cs329z-agents.md:128
- [x] "60,000 plus 19 times 1,500." (why-cut-once-13) - source: 60000 at cs329z-agents.md:112, 19 at cs329z-agents.md:128, 1500 at cs329z-agents.md:124
- [x] "That is 88,500." (why-cut-once-14) - source: 88500 at cs329z-agents.md:129
- [x] "About 18 times fewer uncached tokens, for the same 20 calls." (why-cut-once-15) - source: 18 at cs329z-agents.md:130, 20 at cs329z-agents.md:130
- [x] "Question 1" (quiz panel) - source: 1 at cs329z-agents.md:56
- [x] "Question 2" (quiz panel) - source: 2 at cs329z-agents.md:71
- [x] "Question 3" (quiz panel) - source: 3 at cs329z-agents.md:114
- [x] "Question 4" (quiz panel) - source: 4 at cs329z-agents.md:56
- [x] "Question 5" (quiz panel) - source: 5 at cs329z-agents.md:118
- [x] "Why is one cut to 60,000 tokens cheaper than a cut every turn?" (quiz panel) - source: 60000 at cs329z-agents.md:163
