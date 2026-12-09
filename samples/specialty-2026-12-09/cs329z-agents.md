# Lesson 2026-12-09: Agent design patterns, scaffolds and context management

Track: self-study of the public course CS 329Z "Engineering AI Agents" (Stanford), lecture 6, "Agent Design Patterns
and Scaffolds". These are my own notes in my own words, checked against the public slides and the readings they
name; nothing here is copied from the course.
Slides: https://web.stanford.edu/class/cs329z/slides/lecture06.pdf

Readings: Schluntz and Zhang, "Building effective agents" (Anthropic),
https://www.anthropic.com/engineering/building-effective-agents · LangChain, "Context engineering for agents",
https://www.langchain.com/blog/context-engineering-for-agents · Yao et al., ReAct, https://arxiv.org/abs/2210.03629 ·
Shinn et al., Reflexion, https://arxiv.org/abs/2303.11366 · Wang et al., CodeAct, https://arxiv.org/abs/2402.01030

The question of the lesson: **who decides the next step, and what does the model see when it decides?** The first
half is about control flow (workflow or agent, and the patterns of each). The second half is about the context: what
stays in the prompt, what is cut, and what is kept outside it.

All sources were read on 2026-12-09. Figures from papers are the numbers in their arXiv abstracts.

## Concept

### Workflow or agent: where the control flow lives

| | Workflow | Agent |
| --- | --- | --- |
| Who picks the next step | the code: fixed branches, routes and loops | the model, from what it has observed |
| Strength | predictable, easy to debug and to reproduce | flexible, handles open-ended tasks |
| Fits | tasks with a clear, repeatable structure | tasks that need exploration |
| Example | classify a support ticket, fetch the policy, draft a reply | solve the ticket with tools, step by step |

Anthropic defines workflows as LLMs and tools run through predefined code paths, and agents as LLMs that direct their
own process and tool use. Agents cost more, and their errors can compound. Real systems often mix both. Advice from
the same article: start with the simplest solution, and add complexity only when it measurably improves the result.

**The control flow is in the code (workflow) or in the model's choices (agent).** Pick the simplest one that works.

### Five workflow patterns

| Pattern | What it does | When it helps |
| --- | --- | --- |
| **Prompt chaining** | a fixed series of smaller steps, with checks (gates) between them | a task that splits cleanly; it trades latency for accuracy |
| **Routing** | classify the input, then send it to the right prompt or model | distinct kinds of input; easy cases can go to a smaller, cheaper model |
| **Parallelization** | sectioning (independent parts at once) or voting (the same task several times) | speed, or more confidence from several answers |
| **Orchestrator-workers** | one model splits the task at run time and hands parts to workers | when you cannot know the subtasks in advance |
| **Evaluator-optimizer** | one model writes, another judges and gives feedback, in a loop | only with clear feedback (see below) |

The slides give two conditions for the evaluator-optimizer loop: the feedback can be stated clearly, and an LLM can
actually give it. The generator must also be able to improve from that feedback. Real systems are compositions of
these patterns.

### Agent patterns: reasoning and acting

- **ReAct** interleaves a reasoning step with each action. Its abstract reports absolute success-rate gains of 34 %
  on ALFWorld and 10 % on WebShop over imitation and reinforcement learning methods, with only one or two in-context
  examples. Thinking before acting is still the common shape of agent loops.
- **Reflexion** turns feedback (a score or text) into a written reflection that is kept as memory for the next try.
  No weights change. Its abstract reports 91 % pass@1 on HumanEval, against 80 % for GPT-4. The slides make two
  points: the reflection itself helps, not only the old trajectories; and a model that grades its own answers without
  outside feedback tends to get worse. Reflexion avoids that with feedback from the environment.
- **CRITIC** gives the verifier tools: an agentic verifier.
- **CodeAct** lets the agent act by writing Python code instead of JSON or text actions. Code can hold variables,
  loops and several tool calls in one turn. Its abstract reports up to 20 % higher success rates, across 17 LLMs.
- **Plan, then execute.** ReWOO writes the plan first and runs it without waiting for each observation, which saves
  tokens. LLMCompiler adds parallel execution and replanning. A plan turns part of an agent back into a workflow.
  Today much of this is done with parallel tool calls, but planning still matters.

**Reason before acting; learn from outside feedback, not from self-grading; code is a good action format.**

### Context engineering: two principles

1. **Focus the context.** Keep only what the current step needs. Everything else is context bloat.
2. **Preserve continuity.** Keep the requirements, the goals, the constraints and the progress. In practice that also
   means keeping the prompt prefix stable, so the KV cache stays valid.

The LangChain article names four ways a long context fails: poisoning (a hallucination gets into the context),
distraction (the context overwhelms what the model learned), confusion (extra context sways the answer) and clash
(parts of the context disagree). It groups the fixes as write, select, compress and isolate.

### Five context patterns

| Pattern | What it does | Example in the slides |
| --- | --- | --- |
| **Persistent event log** | keep every event, append only; rebuild the model's input from the log for each call | OpenHands |
| **Memory offloading** | write knowledge to memory or files, so it can be cut from the prompt | MemGPT |
| **Compaction** | the model summarizes earlier turns into fewer tokens | |
| **Observation masking** | cut or hide old tool outputs instead of summarizing them | long outputs of coding agents |
| **Context isolation** | subagents with their own context; progressive disclosure, such as skill files | |

The patterns combine: offload to memory, then compact; build the input from a log and mask old outputs.

**Masking cuts without a model call. Compaction asks a model to summarize.**

### Case study: Pi, a minimal harness

- Its idea: a small harness that you adapt to your workflow, not the other way round.
- Four tools by default: read, bash, edit and write. Other tools can be done through bash.
- Left out on purpose: subagents, permission checks, a plan mode, to-do lists and background bash.
- The loop: ReAct style, on JSON tool calls. The conversation is a tree, so you can go back to an earlier branch.
- The context: an event log turned into the model input, progressive disclosure through skill files, and compaction.
- No safety layer: it runs with the permissions of its process and never asks before acting.

### Tools are an interface too

Anthropic's article adds: give tool definitions as much prompt engineering care as the main prompt, and design tools
so they are hard to misuse ("poka-yoke"). Its example: a tool that always requires absolute file paths.

## Worked example

A real harness, pattern by pattern: the public agent harness ple-harness, written for an engineering benchmark.
Source: `serve.py` at commit `87f9738`, https://github.com/nghiep-pham-ecosys/ple-harness/blob/87f9738552eb0da1fbd7441d7b99a39601e0f0bf/serve.py

1. Its `compact()` cuts the prompt to a target in one pass. The submitted settings start it at 90,000 tokens and cut
   to 60,000 (`submission.yaml`).
2. Step 1 drops the reasoning text of every assistant turn except the newest: **focus the context**.
3. Step 2 cuts old tool results and old tool-call arguments longer than 600 characters, outside the 12 newest
   results: **observation masking**.
4. Step 3 drops the oldest turns and puts `notes.md` and `checklist.md` in their place: **memory offloading**. A model
   call writes the notes only when `notes.md` is empty, and a failed call is never repeated.
5. Step 4 cuts the newest results too, only if the prompt is still too long.
6. Large tool sets are listed by name only; the agent calls `mcp_find` to see one tool's parameters. Documents come
   back only in the pages or lines the agent asks for, at most 20,000 characters per call (`read_doc`):
   **progressive disclosure**.

Why cut once to a target, and not a little every turn? An illustration with assumed numbers, not measurements: a
prompt of 100,000 tokens, a fixed start of 10,000, each call adds about 1,500, and the provider caches by prefix.

- **Cut a little every turn:** each turn cuts one old result at about 20,000 tokens in. Two calls in a row share
  only that first 20,000, so each call sends about 80,000 tokens that miss the cache. 20 calls: about 1,600,000.
- **Cut once to 60,000:** the first call misses 60,000. The next 19 calls add about 1,500 new tokens each:
  60,000 + 19 × 1,500 = 88,500 tokens that miss the cache.
- About 1,600,000 against 88,500: roughly 18 times fewer uncached tokens for the same 20 calls. Cached tokens are
  still billed, but at a lower price. This is "preserve continuity" in numbers.

## Edge cases

- "Agents are always better than workflows." No: when the steps are known, a workflow is cheaper, more predictable and
  easier to debug.
- "Let the model check its own answer" with no new information tends to make the answer worse. Give the checker
  outside feedback: tests, tools or the environment.
- An evaluator-optimizer loop with vague feedback ("make it better") does not converge. The feedback must be specific.
- Compaction is not free: it is one more model call, and it can lose details. Masking costs no model call.
- Cutting a small piece of the prompt on every turn changes the middle of the prompt each time, so the prefix cache
  misses. Cut less often, to a target.
- A minimal harness with no permission checks runs with the full rights of its process: put it in a sandbox.

## Quiz

1. In one phrase, what separates a workflow from an agent? When should you pick a workflow?
   Answer: Where the control flow lives: in the code or in the model's choices. Pick a workflow when the task has a
   clear, repeatable structure and must be predictable and easy to debug.
2. Name the two conditions for an evaluator-optimizer loop, and the third thing the generator needs.
   Answer: The feedback can be stated clearly, and an LLM can give it; the generator must be able to improve from it.
3. How does observation masking differ from compaction?
   Answer: Masking cuts or hides old tool outputs without a model call. Compaction asks a model to summarize the
   history.
4. Why does Reflexion improve scores, when self-grading without feedback tends to make them worse?
   Answer: Reflexion reflects on feedback from the environment, so it has new information. Self-grading has none.
5. What are Pi's four default tools and its three context mechanisms?
   Answer: Read, bash, edit and write; an event log turned into the input, progressive disclosure through skill files,
   and compaction.
6. Which pattern is ReWOO, and what does it save?
   Answer: Plan, then execute: it writes the plan first and runs it without waiting for each observation, so it uses
   fewer tokens.
7. In the worked example, why is one cut to 60,000 tokens cheaper than one small cut every turn?
   Answer: After one cut the prompt prefix stays the same, so later calls hit the cache. A cut every turn changes the
   prefix, so each call misses the cache.
