<!-- Talk file of the narrated specialty explainer for the study lesson cs329z-agents.md (next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/specialty-2026-12-09/cs329z-agents.md --talk samples/specialty-2026-12-09/cs329z-agents.talk.md -->
Title: AI agent design patterns explained: workflows, ReAct and context management
Job: en-2026-12-09-cs329z-agents-explainer
Lang: en
Narrator: Nghiep | host.png

## Intro
[points Today | Workflow or agent | Five workflow patterns | Reasoning and acting: ReAct, Reflexion, CodeAct | Context: two principles and five patterns | Pi, a real harness, the traps and a quiz]
Host: Hello, and welcome to Study notes explained.
Host: The voice you hear is my own voice, cloned by a local AI model.
Host: I'm working through a public course on engineering AI agents.
Host: These are my notes on lecture 6 of CS 329Z, from the public slides.
Host: The notes are in my own words.
Host: Every figure from a paper is the number in its abstract.
Host: The harness numbers come from my own public code.
Host: The lecture is about agent design patterns and scaffolds.
[points Two questions | Who decides the next step? | What does the model see when it decides? | The first is control flow | The second is the context]
Host: When an agent runs, who decides the next step?
Host: You might say the model. That's what makes it an agent.
Host: Sometimes. Sometimes the code decides, and the model only fills in each step.
Host: So there are two questions today. Who decides the next step?
Host: And what does the model see when it decides?
Host: The first is control flow. The second is the context.

## Workflow or agent
[points Where the control flow lives | **Workflow:** the code picks the next step | **Agent:** the model picks it, from what it observed | Workflow: predictable, easy to debug | Agent: flexible, for open-ended tasks]
Host: In a workflow, the code picks the next step.
Host: Fixed branches, fixed routes, fixed loops.
Host: In an agent, the model picks it, from what it has observed so far.
Host: Neither is better in general.
Host: A workflow is predictable, and easy to debug and to reproduce.
Host: An agent is flexible. It can handle tasks that need exploration.
[points A support ticket, two ways | **Workflow:** classify it, fetch the policy, draft a reply | **Agent:** solve it with tools, step by step | Real systems often mix both]
Host: Take a support ticket.
Host: A workflow classifies it, fetches the policy and drafts a reply.
Host: An agent investigates the ticket with tools, one step at a time.
Host: Real systems often mix both.
Host: Anthropic's article adds that agents cost more, and their errors can compound.
Host: Its advice: start with the simplest solution.
Host: Add complexity only when it measurably improves the result.

## Five workflow patterns
[points Five workflow patterns | **Prompt chaining:** fixed steps, with gates | **Routing:** classify, then send to the right model | **Parallelization:** sectioning or voting | **Orchestrator-workers:** subtasks decided at run time | **Evaluator-optimizer:** write, judge, improve]
Host: Anthropic names five workflow patterns.
Host: First, prompt chaining. A task becomes a fixed series of smaller steps.
Host: There are checks, called gates, between the steps.
Host: Chaining trades latency for accuracy.
Host: Second, routing. Classify the input, then send it to the right prompt or model.
Host: Easy cases can go to a smaller, cheaper model.
Host: Third, parallelization, in two forms.
Host: Sectioning runs independent parts at once.
Host: Voting runs the same task several times, and combines the answers.
Host: Fourth, orchestrator-workers. One model splits the task at run time.
Host: It hands the parts to workers.
Host: Unlike sectioning, you cannot know the parts in advance.
Host: Fifth, evaluator-optimizer. One model writes, another judges, in a loop.
[points When does evaluator-optimizer help? | The feedback can be stated clearly | An LLM can actually give that feedback | The writer can improve from it]
Host: Does that loop always help? No. The slides give two conditions.
Host: The feedback can be stated clearly, and an LLM can actually give it.
Host: And the writer must be able to improve from that feedback.
Host: So "make it better" is not feedback.
Host: Real systems are compositions of these five patterns.

## Reasoning and acting
[points ReAct: think, then act | A reasoning step before each action | Over imitation and RL: +34% on ALFWorld, +10% on WebShop | With one or two in-context examples]
Host: Now the agent patterns. They start with ReAct.
Host: The model writes a reasoning step before each action.
Host: Its abstract reports absolute success-rate gains of 34% on ALFWorld.
Host: And 10% on WebShop, over imitation and reinforcement learning methods.
Host: It needed only one or two in-context examples.
Host: Thinking before acting is still the usual shape of an agent loop.
[points Reflexion: learn from feedback | Feedback becomes a written reflection | The reflection is kept as memory | No weights change | 91% pass@1 on HumanEval, GPT-4: 80%]
Host: Next, Reflexion. It takes feedback, a score or a text, and writes a reflection.
Host: That reflection is kept as memory for the next try. No weights change.
Host: Its abstract reports 91% pass@1 on HumanEval, against 80% for GPT-4.
Host: But careful. A model that grades itself, with no outside feedback, tends to get worse.
Host: The slides make that point. Reflexion avoids it.
Host: It reflects on feedback from the environment. That is new information.
Host: CRITIC goes one step further, and gives the verifier tools.
[points CodeAct: code as the action | Python instead of JSON or text actions | Variables, loops, several tools in one turn | Up to 20% higher success, across 17 LLMs]
Host: CodeAct lets the agent act by writing Python code, instead of JSON.
Host: Code holds variables, loops and several tool calls in one turn.
Host: Its abstract reports up to 20% higher success rates, across 17 LLMs.
[points Plan, then execute | **ReWOO:** plan first, run without waiting for each result | Fewer tokens | **LLMCompiler:** parallel execution and replanning | A plan turns part of an agent back into a workflow]
Host: The last idea is plan, then execute.
Host: ReWOO writes the whole plan first, then runs it without waiting for each result.
Host: That saves tokens. LLMCompiler adds parallel execution and replanning.
Host: A plan turns part of an agent back into a workflow.
Host: Today that is mostly parallel tool calls. Planning still matters.

## Context engineering
[points Two principles | **Focus the context:** only what this step needs | **Preserve continuity:** goals, constraints, progress | Keep the prompt prefix stable for the KV cache]
Host: Now the second question. What does the model see?
Host: The slides give two principles.
Host: First, focus the context. Keep only what the current step needs.
Host: The rest is context bloat.
Host: Second, preserve continuity. Keep the goals, the constraints and the progress.
Host: In practice, keep the prompt prefix stable, so the KV cache stays valid.
[points Four ways a long context fails | **Poisoning:** a hallucination gets in | **Distraction:** the context overwhelms what the model learned | **Confusion:** extra context sways the answer | **Clash:** parts of the context disagree]
Host: What goes wrong when the context is too long?
Host: The LangChain article names four failures.
Host: Poisoning: a hallucination gets into the context.
Host: Distraction: the context overwhelms what the model learned.
Host: Confusion: extra context sways the answer. Clash: parts of it disagree.
Host: The article groups the fixes as write, select, compress and isolate.

## Five context patterns
[points Five context patterns | **Event log:** rebuild each input from an append-only log | **Memory offloading:** write it down, then cut it | **Compaction:** the model summarizes old turns | **Observation masking:** cut old tool outputs | **Isolation:** subagents, skill files]
Host: The slides list five context patterns.
Host: First, a persistent event log keeps every event, append only.
Host: Each call rebuilds the model's input from that log. OpenHands works this way.
Host: Second, memory offloading. Write knowledge to memory or a file.
Host: Then it can leave the prompt.
Host: Third, compaction. The model summarizes earlier turns into fewer tokens.
Host: Fourth, observation masking. Cut or hide old tool outputs instead.
Host: The difference matters. Masking cuts without a model call.
Host: Compaction asks a model to summarize.
Host: Masking suits coding agents, whose tool outputs are long.
Host: Fifth, context isolation. Subagents with their own context, and skill files.
Host: These patterns combine. You can offload to memory, then compact.

## Pi, a minimal harness
[points Pi: a minimal harness | Four default tools: read, bash, edit, write | No subagents, permission checks, plan mode or to-dos | A ReAct loop on JSON tool calls | Context: event log, skill files, compaction]
Host: The lecture ends with a case study: Pi, a minimal harness.
Host: You adapt it to your workflow, not the other way round.
Host: It has four tools by default: read, bash, edit and write.
Host: Other tools can be done through bash.
Host: It leaves out subagents, permission checks, a plan mode and to-do lists.
Host: Its loop is ReAct style, on JSON tool calls.
Host: The conversation is a tree, so you can go back to an earlier branch.
Host: For the context, it uses an event log, skill files, and compaction.
Host: One warning. It has no safety layer. It runs with the rights of its process.
Host: So run it in a sandbox.
Host: Anthropic adds one more rule: design each tool so it is hard to misuse.
Host: Its example: always require absolute file paths.

## A real harness
[flow One compaction pass | Drop old reasoning -> Mask old results over 600 characters -> Offload old turns to notes.md -> Cut the newest results if still too long]
Host: Can we see these patterns in real code?
Host: Yes, in my public agent harness for an engineering benchmark, ple-harness.
Host: Its compaction cuts the prompt to a target, in one pass.
Host: The submitted settings start at 90,000 tokens and cut to 60,000.
Host: First, it drops old reasoning text. That is focus the context.
Host: Then it cuts old tool results longer than 600 characters.
Host: It keeps the 12 newest results. That is observation masking.
Host: It drops the oldest turns, and puts a notes file and a checklist in their place.
Host: That is memory offloading.
Host: And large tool sets are listed by name only.
Host: The agent asks for one tool's parameters when it needs them.
Host: Documents come back only in the pages or lines the agent asks for.
Host: Each call returns at most 20,000 characters.
Host: That is progressive disclosure.

## Why cut once
[points Assumed numbers, not measurements | A prompt of 100,000 tokens | A fixed start of 10,000 | Each call adds about 1,500 | The provider caches by prefix]
Host: Why cut once to a target, and not a little every turn?
Host: Let's work it out. These are assumed numbers, not measurements.
Host: A prompt of 100,000 tokens, with a fixed start of 10,000.
Host: Each call adds about 1,500, and the provider caches by prefix.
[points Uncached tokens over 20 calls | **Cut every turn:** about 20 × 80,000 = 1,600,000 | **Cut once to 60,000:** 60,000 + 19 × 1,500 = 88,500 | About 18 times fewer | Illustration with assumed numbers]
Host: Cut a little every turn, at about 20,000 tokens in.
Host: Two calls in a row share only that first 20,000.
Host: So each call misses the cache for about 80,000 tokens.
Host: Over 20 calls, that is about 1,600,000.
Host: Now cut once to 60,000. The first call misses 60,000.
Host: The next 19 calls add about 1,500 new tokens each.
Host: 60,000 plus 19 times 1,500. That is 88,500.
Host: About 18 times fewer uncached tokens, for the same 20 calls.
Host: Cached tokens are still billed, but at a lower price.
Host: This is preserve continuity, in numbers.

## The traps
[points Traps | Agents are **not** always better than workflows | Self-grading with no feedback tends to get **worse** | Vague feedback: the loop does **not** converge | A small cut every turn **breaks** the cache]
Host: Now the traps.
Host: Are agents always better than workflows? No.
Host: When the steps are known, a workflow is cheaper and easier to debug.
Host: Let the model check its own answer, with nothing new? That tends to make it worse.
Host: Give the checker tests, tools or the environment.
Host: An evaluator loop with the feedback "make it better" does not converge.
Host: The feedback must be specific.
Host: And a small cut every turn changes the middle of the prompt, so the cache misses.

## Quiz
[points Quiz | Answer each question aloud before the answer comes]
Host: Now a short quiz. Answer each question aloud before I do.
[points Question 1 | What separates a workflow from an agent?]
Host: Question one. What separates a workflow from an agent?
Host: Answer: where the control flow lives. In the code, or in the model's choices.
[points Question 2 | Two conditions for an evaluator-optimizer loop?]
Host: Question two. What are the two conditions for an evaluator-optimizer loop?
Host: Answer: clear feedback, and an LLM that can give it.
Host: And the writer must be able to improve from it.
[points Question 3 | Why does Reflexion help, when self-grading does not?]
Host: Question three. Why does Reflexion help, when self-grading does not?
Host: Answer: it reflects on feedback from the environment, so it has new information.
[points Question 4 | Pi's four default tools?]
Host: Question four. What are Pi's four default tools?
Host: Answer: read, bash, edit and write.
[points Question 5 | Why is one cut to 60,000 tokens cheaper than a cut every turn?]
Host: Question five. Why is one cut to 60,000 tokens cheaper than a cut every turn?
Host: Answer: the prefix stays the same, so later calls hit the cache.

## Recap
[points Recap | Control flow: in the code or in the model | Start simple; add complexity when it pays | Reason before acting; learn from outside feedback | Focus the context, preserve continuity | Mask, offload, compact, isolate]
Host: Let's recap. The control flow lives in the code, or in the model.
Host: Start with the simplest design, and add complexity only when it pays.
Host: Reason before acting, and learn from outside feedback, not from self-grading.
Host: Focus the context, and keep the prefix stable for the cache.
Host: And mask, offload, compact or isolate, as the task needs.
Host: Next, I'll try these patterns on my own harness.
Host: Thanks for watching. See you in the next lesson.
