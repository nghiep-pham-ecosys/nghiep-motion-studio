# Fact check: AI agent patterns in practice: when each fits, the context toolbox, and tool design

Reviewed-by: Nghiep Pham (approved 2026-12-15 after the narration fixes of #102; every claim re-checked against its source by an independent agent the same day)
Date: 2026-12-14
Narration: 70cc345c4a18

Source: the study lesson cs329z-patterns.md.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

DRAFT for Nghiep's review (written by the lane on 2026-12-15, narrated by the owner's clone): nothing below is
ticked, so the gate's fact check fails until a person checks each claim, ticks it and writes their name after
`Reviewed-by:`. The lesson file is an English lesson in my own words from the study-book section of 16/12 on CS 329Z
lecture 6 (agents: design patterns, scaffolds and context management), with nothing personal and no slide text.

Please read this first: the 09/12 video (en-2026-12-09-cs329z-agents-explainer, samples/specialty-2026-12-09) was
already made from the same lecture and the same study-book content, and went public on 11/12. To avoid a second copy,
this video keeps only the parts the 09/12 video named briefly, and goes deeper into the two readings: when each
workflow pattern fits (with the Anthropic article's examples), when an agent fits, the LangChain write / select /
compress / isolate buckets with their examples and figures, and the Anthropic appendix on tool formats and the ACI.
Left out on purpose because the 09/12 video covers them: ReAct, Reflexion, CRITIC, CodeAct, ReWOO and LLMCompiler and
their figures, the five context patterns of the slides, the Pi case study, and the prompt-cache worked example. Also left
out: the study book's part 2 (applying the lecture to the author's own harness), a plan the lane cannot check in a
public source. The worked example (a small support desk) is NEW TEXT: a design exercise built from the two
articles' own examples, not a system that was built or measured.

Every claim was checked on 2026-12-15 against these sources, fetched that day:

- Anthropic, "Building effective agents" (Erik S. and Barry Zhang, published Dec 19, 2024; the page now opens with a note that much of the tooling has changed since December 2024): https://www.anthropic.com/engineering/building-effective-agents
- The LangChain Team, "Context Engineering" (July 2, 2025): https://www.langchain.com/blog/context-engineering-for-agents
- Slides (title page "Agent Design Patterns and Scaffolds", 86 pages, text layer read for the title only): https://web.stanford.edu/class/cs329z/slides/lecture06.pdf
- Anthropic, "How we built our multi-agent research system" (June 13, 2025): https://www.anthropic.com/engineering/multi-agent-research-system
- Gan and Sun, "RAG-MCP: Mitigating Prompt Bloat in LLM Tool Selection via Retrieval-Augmented Generation", arXiv 2505.03275: https://arxiv.org/abs/2505.03275
- The Claude Code costs page as archived on 2025-07-01: http://web.archive.org/web/20250701153337/https://docs.anthropic.com/en/docs/claude-code/costs

Course page: https://cs329z.stanford.edu/ lists both readings for lecture 6 (Schluntz & Zhang, "Building Effective AI
Agents", Anthropic 2024; LangChain, "Context Engineering", 2025), next to ReAct (checked 2026-12-15).
Every figure in the video is a figure the LangChain article quotes from another source. Fixed on 2026-12-15 after a
re-check against the primary sources: the token cost is "about 15x" in Anthropic's post (the LangChain article says
"up to"); the tool-selection figure is one paper, RAG-MCP (43.13 % vs 13.62 %); the 95 % auto-compact is on the archived
Claude Code costs page; the 200,000-token cut is said of that 2025 Anthropic system; the state object keeps fields out of
the model's view until needed (the article: "isolate information in other fields for more selective use").

- [x] "Lecture 6 is about agent design patterns, scaffolds and context." (intro-4) - source: 6 at cs329z-patterns.md:3
- [x] "Anthropic: Building effective agents, December 2024" (intro panel) - source: 2024 at cs329z-patterns.md:8
- [x] "LangChain: Context Engineering, July 2025" (intro panel) - source: 2025 at cs329z-patterns.md:10
- [x] "Sign 1: the answer clearly improves when a person states feedback" (when-each-workflow-fits panel) - source: cs329z-patterns.md:54-55
- [x] "Sign 2: a model can give that feedback" (when-each-workflow-fits panel) - source: cs329z-patterns.md:54-55
- [x] "Anthropic's researcher saves its plan: a window over 200,000 tokens is cut" (the-context-toolbox panel) - source: 200000 at cs329z-patterns.md:91
- [x] "In that system, a context over 200,000 tokens gets cut." (the-context-toolbox-14) - source: 200000 at cs329z-patterns.md:91
- [x] "Retrieval over tool descriptions: tool selection 3-fold more accurate" (the-context-toolbox panel) - source: 3 at cs329z-patterns.md:94; RAG-MCP, https://arxiv.org/abs/2505.03275 ("more than triples tool selection accuracy (43.13% vs 13.62% baseline) on benchmark tasks")
- [x] "On its benchmark, tool selection was about 3 times more accurate." (the-context-toolbox-21) - source: 3 at cs329z-patterns.md:94; RAG-MCP, https://arxiv.org/abs/2505.03275 ("more than triples tool selection accuracy (43.13% vs 13.62% baseline) on benchmark tasks")
- [x] "Claude Code compacted after 95 % of the window (July 2025)" (the-context-toolbox panel) - source: 95 at cs329z-patterns.md:92, 2025 at cs329z-patterns.md:19
- [x] "In July 2025, that was after 95 % of the window was used." (the-context-toolbox-28) - source: 2025 at cs329z-patterns.md:19, 95 at cs329z-patterns.md:92
- [x] "Cost: about 15 times the tokens of chat" (the-context-toolbox panel) - source: 15 at cs329z-patterns.md:156; Anthropic, https://www.anthropic.com/engineering/multi-agent-research-system ("multi-agent systems use about 15× more tokens than chats")
- [x] "The cost: Anthropic reports about 15 times more tokens than chat." (the-context-toolbox-35) - source: 15 at cs329z-patterns.md:95; Anthropic, https://www.anthropic.com/engineering/multi-agent-research-system ("multi-agent systems use about 15× more tokens than chats")
- [x] "Question 1" (quiz panel) - source: 1 at cs329z-patterns.md:138
- [x] "Question 2" (quiz panel) - source: 2 at cs329z-patterns.md:140
- [x] "Question 3" (quiz panel) - source: 3 at cs329z-patterns.md:94
- [x] "Question 4" (quiz panel) - source: 4 at cs329z-patterns.md:143
- [x] By hand: workflows run LLMs and tools through predefined code paths; agents let the LLM direct its own process and tool use; both build on the augmented LLM (retrieval, tools, memory) - source: Anthropic article ("What are agents?"; "Building block: The augmented LLM")
- [x] By hand: find the simplest solution; agentic systems trade latency and cost for better task performance; for many applications one LLM call with retrieval and in-context examples is enough; add complexity only when it demonstrably improves outcomes - source: Anthropic article ("When (and when not) to use agents"; "Combining and customizing these patterns")
- [x] By hand: frameworks simplify the start but add layers that can obscure prompts and responses and make debugging harder; start with LLM APIs directly, many patterns take a few lines of code; understand the code under a framework - source: Anthropic article ("When and how to use frameworks")
- [x] By hand: prompt chaining fits a task that splits cleanly into fixed subtasks, trading latency for accuracy; examples marketing copy then translation, outline checked then document - source: Anthropic article ("Workflow: Prompt chaining")
- [x] By hand: routing fits distinct categories that can be classified accurately; examples general questions, refund requests and technical support to different processes, prompts and tools; easy questions to smaller cost-efficient models; without routing, optimizing for one kind of input can hurt others (in the article; not used in the lesson or the video) - source: Anthropic article ("Workflow: Routing")
- [x] By hand: sectioning and voting; guardrails with one call answering and another screening tend to perform better than one call doing both; one call per aspect of an eval; several prompts review code for vulnerabilities; vote thresholds - source: Anthropic article ("Workflow: Parallelization")
- [x] By hand: orchestrator-workers fits when you cannot predict the subtasks; the orchestrator decides them from the input, unlike parallelization; examples coding changes to multiple files, search over multiple sources - source: Anthropic article ("Workflow: Orchestrator-workers")
- [x] By hand: evaluator-optimizer fits clear evaluation criteria and refinement with measurable value; two signs: responses demonstrably improve when a human articulates feedback, and the LLM can provide such feedback; example literary translation - source: Anthropic article ("Workflow: Evaluator-optimizer")
- [x] By hand: an agent is typically an LLM using tools based on environmental feedback in a loop; for open-ended problems where the number of steps cannot be predicted and no fixed path can be hard-coded - source: Anthropic article ("Agents"; "When to use agents")
- [x] By hand: ground truth from the environment at each step (tool results, code execution); stopping conditions such as a maximum number of iterations; pause for human feedback at checkpoints; higher costs and compounding errors; test in sandboxed environments with guardrails - source: Anthropic article ("Agents")
- [x] By hand: agents add the most value for tasks with conversation and action, clear success criteria, feedback loops and meaningful human oversight; two cases customer support and coding; tests verify code, but human review is still needed for the wider system requirements - source: Anthropic article ("Appendix 1: Agents in practice")
- [x] By hand: three principles: simplicity, transparency (show the planning steps), a carefully crafted agent-computer interface - source: Anthropic article ("Summary")
- [x] By hand: Karpathy's analogy as the article gives it: the LLM is like a CPU, the context window like RAM with limited capacity; long runs and tool feedback can exceed the window, balloon cost and latency, or degrade performance - source: LangChain article ("Context Engineering"; "Context Engineering for Agents")
- [x] By hand: the four buckets write, select, compress, isolate, and their examples (scratchpad as a file or a state field; long-term memories; instruction files such as CLAUDE.md or rules files; embeddings for memory indexing; RAG over tool descriptions; summarization of the trajectory and of token-heavy tool calls; trimming by hard-coded heuristics; sub-agents with their own context windows; a sandbox that keeps objects such as images as variables; a state object whose other fields isolate information from the LLM for more selective use) - source: LangChain article (sections Write, Select, Compress, Isolate)
- [x] By hand: "In that system, a context over 200,000 tokens gets cut", said of Anthropic's multi-agent researcher (2025) saving its plan - source: LangChain article, quoting Anthropic ("if the context window exceeds 200,000 tokens it will be truncated and it is important to retain the plan")
- [x] By hand: the article cites a paper on retrieval over tool descriptions; on its benchmark, tool selection was about 3 times more accurate - source: LangChain article ("Some recent papers have shown that this improve tool selection accuracy by 3-fold", linking RAG-MCP) and RAG-MCP, arXiv 2505.03275, https://arxiv.org/abs/2505.03275 ("more than triples tool selection accuracy (43.13% vs 13.62% baseline) on benchmark tasks")
- [x] By hand: Claude Code compacted automatically after 95 % of the window, as described in July 2025 - source: LangChain article ("Claude Code runs 'auto-compact' after you exceed 95% of the context window") and the Claude Code costs page archived on 2025-07-01, http://web.archive.org/web/20250701153337/https://docs.anthropic.com/en/docs/claude-code/costs ("Claude uses auto-compact by default when context exceeds 95% capacity")
- [x] By hand: multi-agent systems use about 15 times more tokens than chat, as reported by Anthropic - source: Anthropic, "How we built our multi-agent research system" (June 13, 2025), https://www.anthropic.com/engineering/multi-agent-research-system ("multi-agent systems use about 15× more tokens than chats"); the LangChain article says "up to 15×"
- [x] By hand: memory selection gone wrong: an assistant put a user's location from memory into an image he had asked for - source: LangChain article (Simon Willison's example: "ChatGPT fetched his location from memories and unexpectedly injected it into a requested image")
- [x] By hand: a summary can drop a specific event or decision; subagents cost tokens and need coordination - source: LangChain article ("Summarization can be a challenge if specific events or decisions need to be captured"; multi-agent challenges: token use, planning, coordination)
- [x] By hand: before context work, a way to see token use across the agent, and a simple test of whether context engineering helps or hurts - source: LangChain article ("Context Engineering with LangSmith / LangGraph")
- [x] By hand: tool definitions deserve as much prompt engineering attention as the overall prompt; a diff needs the changed line count in the chunk header before the new code; code inside JSON needs extra escaping of newlines and quotes - source: Anthropic article ("Appendix 2: Prompt engineering your tools")
- [x] By hand: three format rules: enough tokens to think before writing itself into a corner; a format close to text seen on the internet; no formatting overhead such as counting thousands of lines or string-escaping code - source: Anthropic article (Appendix 2)
- [x] By hand: ACI with as much effort as HCI; put yourself in the model's shoes; a description like a great docstring for a junior developer with example usage, edge cases, input format and boundaries from other tools; test with many example inputs; poka-yoke the arguments - source: Anthropic article (Appendix 2)
- [x] By hand: the SWE-bench agent: more time on the tools than on the overall prompt; mistakes with relative file paths after leaving the root directory; the tool changed to always require absolute paths, then used flawlessly ("without errors" in the video) - source: Anthropic article (Appendix 2)
- [x] By hand: the worked example (a small support desk in eight steps, the flow card) is NEW TEXT, a design exercise built from the articles' examples (routing of support queries, a smaller model for easy questions, guardrails by sectioning, an agent for the open part with tools to pull customer data and update tickets, stopping conditions and human checkpoints, scratchpad, tool selection, trimming, subagents, poka-yoke, success as a resolved request); nothing in it was built or measured - source: Anthropic article (routing, parallelization, agents, Appendix 1 "Customer support", Appendix 2) and LangChain article; read as new text
- [x] By hand: the traps restate the claims above (frameworks hide prompts; subagents cost tokens and need coordination; summaries are a model call and can drop details; memory selection can go wrong; tests verify function, not fit; a valid schema can still be easy to misuse, the last one is the lane's reading of "poka-yoke your tools") - source: the claims above
- [x] By hand: the quiz (4 of the 6 questions in the lesson file) repeats claims above - source: the claims above
