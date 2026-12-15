# Lesson 2026-12-14: Agent patterns in practice: when each one fits, the context toolbox, and tools as an interface

Track: self-study of the public course CS 329Z "Engineering AI Agents" (Stanford), lecture 6, "Agent Design Patterns
and Scaffolds". These are my own notes in my own words. They go deeper into two readings that go with the lecture;
nothing here is copied from the course.
Slides: https://web.stanford.edu/class/cs329z/slides/lecture06.pdf

Readings: Schluntz and Zhang, "Building effective agents" (Anthropic, December 2024),
https://www.anthropic.com/engineering/building-effective-agents · The LangChain Team, "Context Engineering"
(July 2025), https://www.langchain.com/blog/context-engineering-for-agents

An earlier lesson (2026-12-09) drew the map of this lecture: workflow or agent, the five workflow patterns, ReAct,
Reflexion and CodeAct, the five context patterns, the Pi harness. This lesson does not repeat that map. It asks three
practical questions instead: **when does each pattern fit, which tools do you have for the context, and how do you
design the tools an agent calls?**

All sources were read on 2026-12-15. Every figure below is quoted from a reading, with the reading named. Both
readings are dated: the Anthropic article itself notes that much of the tooling it describes has changed since
December 2024, and the LangChain article describes products as they were in July 2025.

## Concept

### Start with less

Anthropic calls all these systems agentic, and splits them in two. **Workflows** run models and tools through code
paths fixed in advance. **Agents** let the model direct its own process and tool use.

The building block of both is an **augmented LLM**: a model with retrieval, tools and memory. Before any pattern, the
article's advice is to find the simplest solution that works. Agentic systems usually trade latency and cost for
better task performance. For many applications, one well-optimized model call, with retrieval and in-context
examples, is enough.

On frameworks: they make the start easy, but they add layers that can hide the real prompts and responses, which
makes debugging harder. The advice is to start with the model API directly, since many patterns take a few lines of
code, and to understand the code under any framework you use.

**Add a step only when you can measure that it helps.**

### When each workflow fits

| Pattern | Fits when | Examples in the article |
| --- | --- | --- |
| **Prompt chaining** | the task splits cleanly into fixed subtasks; you trade latency for accuracy | write marketing copy, then translate it; write an outline, check it, then write the document |
| **Routing** | inputs fall into distinct categories, and you can classify them accurately | send general questions, refund requests and technical support to different prompts and tools; send easy questions to a smaller, cheaper model |
| **Parallelization: sectioning** | independent parts can run at once, or each aspect needs its own focus | one call answers while another screens the request (guardrails); one call per aspect of an eval |
| **Parallelization: voting** | several attempts give more confidence | several prompts review code for vulnerabilities; vote thresholds to balance false positives and negatives |
| **Orchestrator-workers** | you cannot predict the subtasks | coding changes across many files; search over many sources |
| **Evaluator-optimizer** | clear evaluation criteria, and refinement gives measurable value | literary translation; search that needs several rounds |

The guardrail example has a reason attached: a separate call that screens the request tends to work better than one
call that both answers and screens. Orchestrator-workers looks like parallelization on a diagram; the difference is
that the orchestrator decides the subtasks from the input, at run time.

The article gives two signs that an evaluator-optimizer loop fits: the answer gets clearly better when a person states
their feedback, and a model can give that kind of feedback itself.

### When an agent fits

An agent is usually simple to build: a model that uses tools, based on feedback from the environment, in a loop. Use
one for open-ended problems where you cannot predict the number of steps, and cannot hard-code a path. Three rules
come with it:

- At each step, the agent needs **ground truth from the environment**: a tool result, or the output of code it ran.
- Keep control with **stopping conditions**, such as a maximum number of iterations, and checkpoints where it can
  pause for a person.
- Autonomy means higher cost and errors that can compound, so test it **in a sandbox**, with guardrails.

Where do agents add the most value? The article names tasks that need both conversation and action, with clear
success criteria, a feedback loop, and real human oversight. Its two cases are customer support and coding. Coding
fits well because automated tests can verify a solution and give the agent feedback. Even there, the article says,
human review is still needed to check that a solution fits the wider system.

Three principles close the article: keep the design simple, make the agent's planning steps visible, and build the
agent-computer interface with care.

### The context toolbox: write, select, compress, isolate

The LangChain article starts from an analogy it credits to Andrej Karpathy: the model is like a CPU, and its context
window is like RAM, with a limited size. Long agent runs fill that window with tool feedback. That can overflow the
window, raise cost and latency, and make the agent worse. It groups the fixes into four buckets.

| Bucket | Idea | Examples in the article |
| --- | --- | --- |
| **Write** | save context outside the window | a scratchpad (a file, or a field in the run state) for the plan; memories that last across sessions |
| **Select** | pull only the relevant context back in | instruction files a coding agent always loads; memory search with embeddings; retrieval over tool descriptions |
| **Compress** | keep only the tokens the task needs | summarize the trajectory; summarize heavy tool results; trim old messages by a rule |
| **Isolate** | split the context | subagents with their own windows; a code sandbox that holds big objects; fields of a state object kept out of the model's view until they are needed |

Some numbers the article quotes, each from another source:

- Anthropic's multi-agent researcher saves its plan to memory, because a context window over 200,000 tokens is cut.
- Claude Code ran an automatic compaction after 95 % of the context window was used (as the article described it in
  July 2025).
- Retrieval over tool descriptions improved tool selection accuracy 3-fold in recent papers.
- Multi-agent systems use about 15 times more tokens than chats, as Anthropic reports for its research system.

Each bucket has a cost. Memory selection can go wrong: the article's example is a chat assistant that put a user's
location from its memory into an image he had asked for. Summaries can lose a specific event or decision. Subagents
cost tokens and need coordination.

Before any of this, the article asks for two things: a way to see token use across the agent's steps, and a simple
test of whether a context change helps or hurts.

**Measure where the tokens go first; then write, select, compress or isolate.**

### Tools are an interface: the ACI

Anthropic's appendix on tools makes one point: tool definitions deserve as much prompt engineering as the main prompt.

Some formats are harder for a model to write, even when they hold the same content:

- A diff needs the number of changed lines in its header before the new code is written.
- Code inside JSON needs extra escaping of newlines and quotes, compared with Markdown.

Its three format rules: give the model enough tokens to think before it writes itself into a corner; keep the format
close to text the model has seen on the internet; and remove formatting overhead, such as counting thousands of lines
or escaping code.

Then design the agent-computer interface (ACI) with the same effort as a human-computer interface:

- Put yourself in the model's shoes: would the tool be obvious from its description and parameters?
- Write the description like a good docstring for a junior developer: example usage, edge cases, input format, and
  where this tool ends and the next one begins.
- Test the tools: run many example inputs, and look at the mistakes the model makes.
- **Poka-yoke** the tools: change the arguments so mistakes are harder to make.

The article's own story: building its agent for SWE-bench, the team spent more time on the tools than on the overall
prompt. The model made mistakes with relative file paths after it left the root directory. The tool was changed to
always require absolute paths, and the model then used it without errors.

**If a person would have to think hard to use a tool, so does the model.**

## Worked example

Design an agent for a small support desk, step by step, with the two readings. This is a design exercise, not a
system I have built or measured.

1. **Start without an agent.** Most questions are answered from a help page. One model call with retrieval over the
   help pages may be enough. Measure that first.
2. **Route.** Questions fall into three kinds: general questions, refund requests and technical problems. A routing
   step sends each kind to its own prompt and tools. Easy, common questions can go to a smaller, cheaper model.
3. **Guard in parallel.** One call screens each request while another drafts the answer. This is sectioning.
4. **An agent only for the open part.** Technical problems need several steps that you cannot predict. That part
   becomes an agent: tools to read the account, search the knowledge base, and update the ticket.
5. **Ground truth and stops.** Every step reads a real tool result. Set a maximum number of steps, and a checkpoint
   where a person approves a refund.
6. **Context.** Write the customer's request and the plan to a scratchpad. Select only the tools this kind of ticket
   needs. Trim old tool output. Give a long search to a subagent, and keep only its summary.
7. **Tools.** Name each tool and parameter so it is obvious; for example, require a full ticket ID, not a guess.
   Test the tools on many example tickets.
8. **Measure.** Success is a resolved request, which the article calls a clear success criterion for support.

## Edge cases

- "A framework will make my agent better." It can hide the prompts and responses; know the code under it.
- "Split everything into subagents." Subagents isolate context, but they cost tokens (about 15 times the tokens of chat,
  as Anthropic reports) and need coordination.
- "Summaries are free." A summary is another model call, and it can drop the one decision you needed.
- "Memory always helps." Selection can pull in a memory that does not belong in this task.
- "Tests prove the agent's code is right." Tests verify function; a person still checks that it fits the wider
  system.
- "A tool is fine if its JSON schema is valid." A valid schema can still be easy to misuse; test it with the model and
  make mistakes harder.

## Quiz

1. What does the Anthropic article recommend before you add any agentic pattern?
   Answer: Find the simplest solution; often one model call with retrieval and examples is enough. Add steps only when they measurably help.
2. What is the difference between orchestrator-workers and parallelization?
   Answer: In orchestrator-workers the subtasks are not fixed in advance; the orchestrator decides them from the input.
3. Give the two signs that an evaluator-optimizer loop fits.
   Answer: The answer clearly improves when a person states feedback, and a model can give that feedback.
4. Name the four buckets of context engineering in the LangChain article.
   Answer: Write, select, compress and isolate.
5. Why is code inside JSON harder for a model than code in Markdown?
   Answer: It needs extra escaping of newlines and quotes.
6. What change fixed the file-path mistakes of the SWE-bench agent?
   Answer: The tool was changed to always require absolute file paths.
