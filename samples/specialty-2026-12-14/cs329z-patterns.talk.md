<!-- Talk file of the narrated specialty explainer for the study lesson cs329z-patterns.md (next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/specialty-2026-12-14/cs329z-patterns.md --talk samples/specialty-2026-12-14/cs329z-patterns.talk.md -->
Title: AI agent patterns in practice: when each fits, the context toolbox, and tool design
Job: en-2026-12-14-cs329z-patterns-explainer
Lang: en
Narrator: Nghiep | @host

## Intro
Short: Two readings behind agent design patterns | Part 2 of my notes on agent patterns: two readings, and three questions on patterns, context and tools. | Phần 2 ghi chú về mẫu thiết kế agent: hai bài đọc và ba câu hỏi về mẫu, ngữ cảnh và công cụ.
[points Today | Start with less | When each workflow fits | When an agent fits | The context toolbox | Tools as an interface | A worked design, the traps and a quiz]
Host: Hello, and welcome to Study notes explained.
Host: The voice you hear is my own voice, cloned by a local AI model.
Host: I'm working through a public course on engineering AI agents, CS 329Z.
Host: Lecture 6 is about agent design patterns, scaffolds and context.
Host: An earlier video drew the map of that lecture.
Host: This one goes deeper into two readings that go with it.
[points Two readings | Anthropic: Building effective agents, December 2024 | LangChain: Context Engineering, July 2025 | Both are dated: tools change fast | Every figure is quoted from one of them]
Host: The first reading is Anthropic's article, Building effective agents.
Host: The second is LangChain's article on context engineering.
Host: Both are dated, and tools change fast.
Host: So I keep the ideas, and I name the source of every figure.
[points Three questions | When does each pattern fit? | Which tools do you have for the context? | How do you design the tools an agent calls?]
Host: Three questions today. When does each pattern fit?
Host: Which tools do you have to manage the context?
Host: And how do you design the tools an agent calls?

## Start with less
[points Two kinds of agentic system | Workflows: models and tools on fixed code paths | Agents: the model directs its own process and tools | Both start from an augmented LLM | source cs329z-patterns.md]
Host: Anthropic calls all these systems agentic, and splits them in two.
Host: Workflows run models and tools on code paths fixed in advance.
Host: Agents let the model direct its own process, and its own tool use.
Host: Both are built from one block: an augmented LLM.
[points Before any pattern | Find the simplest solution that works | Agentic systems trade latency and cost for performance | Often one model call with retrieval and examples is enough | Add a step only when you can measure that it helps]
Host: Before any pattern, the article gives one piece of advice.
Host: Find the simplest solution that works.
Host: Agentic systems usually trade latency and cost for better results.
Host: For many applications, one good model call is enough.
Host: Give it retrieval, and a few examples in the prompt.
Host: Add a step only when you can measure that it helps.
[points On frameworks | They make the start easy | They add layers that hide the prompts and responses | Start with the model API directly | Know the code under any framework you use]
Host: The article also has a word on frameworks.
Host: They make the start easy.
Host: But they add layers that can hide the real prompts and responses.
Host: Its advice: start with the model API directly.
Host: And if you use a framework, know the code under it.

## When each workflow fits
[points Prompt chaining | Fits: the task splits into fixed subtasks | Trade latency for accuracy | Example: write marketing copy, then translate it | Example: write an outline, check it, then write the document]
Host: Now, when does each workflow fit?
Host: Prompt chaining fits when a task splits cleanly into fixed steps.
Host: Each call gets an easier job, so you trade time for accuracy.
Host: The article's examples: write marketing copy, then translate it.
Host: Or write an outline, check it, and only then write the document.
[points Routing | Fits: distinct kinds of input you can classify well | Example: general questions, refunds and technical support each get their own prompt and tools | Example: easy questions go to a smaller, cheaper model]
Host: Routing fits when inputs fall into distinct kinds.
Host: And when you can classify them accurately.
Host: Example: a support desk.
Host: General questions, refund requests and technical support.
Host: Each kind gets its own prompt and its own tools.
Host: Another example: send easy questions to a smaller, cheaper model.
[points Parallelization | Sectioning: independent parts at once, or one call per aspect | Guardrails: one call answers, another screens the request | Voting: several attempts for more confidence | Several prompts review code for vulnerabilities]
Host: Parallelization comes in two forms.
Host: Sectioning runs independent parts at the same time.
Host: The article's example is a guardrail.
Host: One call answers the user, while another call screens the request.
Host: The article says that tends to work better than one call doing both.
Host: Voting runs the same task several times, for more confidence.
Host: For example, several prompts each review code for vulnerabilities.
[points Orchestrator-workers | Fits: you cannot predict the subtasks | The orchestrator decides them from the input, at run time | Example: coding changes across many files | Example: search over many sources]
Host: Orchestrator-workers fits when you cannot predict the subtasks.
Host: Unlike parallelization, the orchestrator decides the subtasks at run time.
Host: Example: a coding change across many files.
[points Evaluator-optimizer | Fits: clear criteria, and refinement adds measurable value | Sign 1: the answer clearly improves when a person states feedback | Sign 2: a model can give that feedback | Example: literary translation]
Host: Evaluator-optimizer fits when you have clear criteria.
Host: And when each round of refinement adds measurable value.
Host: The article gives two signs.
Host: First, the answer clearly gets better when a person states their feedback.
Host: Second, a model can give that kind of feedback itself.
Host: Its example is literary translation, where a critic catches nuances.

## When an agent fits
[points An agent | A model that uses tools, from environment feedback, in a loop | Fits: open-ended problems | You cannot predict the number of steps | You cannot hard-code a path]
Host: Now agents.
Host: An agent is a model that uses tools in a loop.
Host: Feedback from the environment guides each turn.
Host: Use one for open-ended problems.
Host: Where you cannot predict the number of steps, and cannot hard-code a path.
[points Three rules | Ground truth from the environment at every step | Stopping conditions and human checkpoints | Test in a sandbox, with guardrails]
Host: Three rules come with it.
Host: First, ground truth at every step.
Host: The agent should read a real tool result, or the output of code it ran.
Host: Second, set stopping conditions, like a maximum number of iterations.
Host: And add checkpoints, where it can pause for a person.
Host: Third, autonomy means higher cost, and errors that can compound.
Host: So test it in a sandbox, with guardrails.
[points Where agents add the most value | Conversation and action together | Clear success criteria | A feedback loop | Real human oversight | Cases: customer support and coding]
Host: Where do agents add the most value?
Host: In tasks that need both conversation and action.
Host: With clear success criteria, a feedback loop, and real human oversight.
Host: The article names two cases: customer support, and coding.
Host: Coding fits well, because automated tests can verify a solution.
Host: But even there, a person still checks that it fits the wider system.
[points Three principles | Keep the design simple | Make the planning steps visible | Build the agent-computer interface with care]
Host: The article closes with three principles.
Host: Keep the design simple.
Host: Make the agent's planning steps visible.
Host: And build the agent-computer interface with care. More on that soon.

## The context toolbox
[points Context is RAM | The model is like a CPU | The context window is like RAM, with a limited size | Long runs fill it with tool feedback | Cost and latency rise; the agent can get worse | source cs329z-patterns.md]
Host: Now the second reading, on context.
Host: It starts from an analogy it credits to Andrej Karpathy.
Host: The model is like a CPU. Its context window is like RAM.
Host: A long agent run fills that window with tool feedback.
Host: That can overflow the window, and raise cost and latency.
[points Four buckets | Write: save context outside the window | Select: pull only the relevant part back in | Compress: keep only the tokens the task needs | Isolate: split the context]
Host: The article sorts the fixes into four buckets.
Host: Write, select, compress, and isolate.
[points Write | A scratchpad for the plan: a file, or a field in the run state | Memories that last across sessions | Anthropic's researcher saves its plan: a window over 200,000 tokens is cut]
Host: Write means saving context outside the window.
Host: A scratchpad holds the plan, as a file or a field in the run state.
Host: Memories last longer, across sessions.
Host: One example in the article: Anthropic's multi-agent researcher.
Host: It saves its plan to memory first.
Host: In that system, a context over 200,000 tokens gets cut.
Host: And the plan must survive that.
[points Select | Instruction files a coding agent always loads | Memory search with embeddings | Retrieval over tool descriptions: tool selection 3-fold more accurate | Risk: the wrong memory comes back]
Host: Select means pulling back in only what this step needs.
Host: A coding agent may always load an instruction file.
Host: A larger memory needs search, for example with embeddings.
Host: Tools can be selected too.
Host: The article cites a paper on retrieval over tool descriptions.
Host: On its benchmark, tool selection was about 3 times more accurate.
Host: But selection can go wrong.
Host: Its example: an assistant took a user's location from memory.
Host: Then it put the location into an image he had asked for.
[points Compress | Summarize the whole trajectory | Summarize heavy tool results | Trim old messages by a rule | Claude Code compacted after 95 % of the window (July 2025)]
Host: Compress means keeping only the tokens the task needs.
Host: You can summarize the whole trajectory, or just the heavy tool results.
Host: The article says Claude Code compacted on its own.
Host: In July 2025, that was after 95 % of the window was used.
Host: Or you can trim: drop old messages by a simple rule, with no model call.
Host: The risk: a summary can drop the one decision you needed.
[points Isolate | Subagents with their own windows | A code sandbox that holds big objects | State fields kept out of view until needed | Cost: about 15 times the tokens of chat]
Host: Isolate means splitting the context.
Host: Subagents each get their own window, and a narrower task.
Host: A code sandbox can hold big objects, like images, as variables.
Host: And a state object can keep fields out of the model's view until they are needed.
Host: The cost: Anthropic reports about 15 times more tokens than chat.
[points Before any of this | See where the tokens go, step by step | Test whether a context change helps or hurts]
Host: And before any of this, the article asks for two things.
Host: A way to see where the tokens go, step by step.
Host: And a simple test of whether a change helps or hurts.
Host: Measure first. Then write, select, compress or isolate.

## Tools as an interface
[points Tool formats | A diff needs the line count in its header first | Code in JSON needs extra escaping | Same content, harder to write | source cs329z-patterns.md]
Host: The last part is back in Anthropic's article, in its appendix on tools.
Host: One point: tool definitions deserve as much care as the main prompt.
Host: Some formats are simply harder for a model to write.
Host: A diff needs the number of changed lines in its header, before the new code exists.
Host: Code inside JSON needs extra escaping of newlines and quotes.
[points Three format rules | Give the model room to think first | Keep the format close to text it has seen | Remove overhead: no counting lines, no escaping]
Host: So the article has three rules for formats.
Host: Give the model enough tokens to think before it writes itself into a corner.
Host: Keep the format close to text the model has seen on the internet.
Host: And remove overhead, like counting thousands of lines, or escaping code.
[points Design the ACI | Put yourself in the model's shoes | Write each description like a docstring for a junior developer | Test the tools on many example inputs | Poka-yoke: make mistakes harder]
Host: Then treat the tools as an interface: the agent-computer interface.
Host: Put yourself in the model's shoes. Is the tool obvious from its description?
Host: Write each description like a docstring for a junior developer.
Host: Add example usage, edge cases, the input format, and where this tool ends.
Host: Test the tools on many inputs, and look at the model's mistakes.
Host: And poka-yoke them: change the arguments, so mistakes are harder to make.
[points The SWE-bench story | More time on the tools than on the prompt | Relative paths failed outside the root folder | The tool now requires absolute paths | Then: no more path mistakes]
Host: The article's own story is about its agent for SWE-bench.
Host: The team spent more time on the tools than on the overall prompt.
Host: The model made mistakes with relative file paths, after it left the root folder.
Host: So the tool was changed to always require absolute paths.
Host: After that, the model used it without errors.
Host: If a person would have to think hard to use a tool, so does the model.

## A worked design
[points A small support desk | A design exercise, not a system I built or measured | Start without an agent | Route three kinds of question | Guard in parallel]
Host: Now a worked example. It is a design exercise.
Host: I have not built or measured this system.
Host: Step one: start without an agent.
Host: One model call with retrieval over the help pages may be enough. Measure it.
Host: Step two: route.
Host: General questions, refund requests and technical problems.
Host: Each kind gets its own prompt and tools.
Host: Easy, common questions can go to a smaller, cheaper model.
Host: Step three: guard in parallel. One call screens, another drafts.
[flow Where the agent goes | request -> router -> help page answer, refund workflow, technical agent]
Host: Step four: an agent only for the open part.
Host: Technical problems need steps you cannot predict.
Host: The agent can read the account, search the knowledge base, and update the ticket.
Host: Step five: ground truth and stops.
Host: There is a maximum number of steps, and a person approves every refund.
[points Context and tools | Write the request and plan to a scratchpad | Select only the tools this kind of ticket needs | Trim old tool output; a subagent for long searches | Require a full ticket ID, not a guess | Measure: a resolved request]
Host: Step six: the context.
Host: Write the request and the plan to a scratchpad.
Host: Select only the tools this kind of ticket needs.
Host: Trim old tool output, and give a long search to a subagent.
Host: Step seven: name each tool and parameter so it is obvious.
Host: For example, require a full ticket ID, so a wrong guess is harder to make.
Host: Step eight: measure. Success is a resolved request.

## The traps
Short: Six traps when you build an AI agent | Six common traps: frameworks, subagents, summaries, memory, tests and tool schemas. | Sáu cái bẫy hay gặp khi xây agent: framework, subagent, tóm tắt, bộ nhớ, test và schema công cụ.
[points Traps: six false beliefs | A framework will make it better | Split everything into subagents | Summaries are free | Memory always helps | Tests prove the code fits | A valid schema means a good tool]
Host: Now the traps.
Host: A framework will make my agent better? It can hide the prompts. Know the code under it.
Host: Split everything into subagents? They cost tokens, and they need coordination.
Host: Summaries are free? A summary is another model call, and it can drop details.
Host: Memory always helps? Selection can pull in a memory that does not belong.
Host: Tests prove the agent's code is right? They verify function, not fit.
Host: A valid schema means a good tool? A valid tool can still be easy to misuse.

## Quiz
[points Quiz | Answer each question aloud before the answer comes]
Host: Now a short quiz. Answer each question aloud before I do.
[points Question 1 | What does Anthropic recommend before any agentic pattern?]
Host: Question one. What does Anthropic recommend before any agentic pattern?
Host: Answer: the simplest solution. Often one model call with retrieval is enough.
[points Question 2 | What are the two signs that an evaluator-optimizer loop fits?]
Host: Question two. What are the two signs that an evaluator-optimizer loop fits?
Host: Answer: a person's feedback clearly improves the answer.
Host: And a model can give that feedback itself.
[points Question 3 | Why is code inside JSON harder for a model to write?]
Host: Question three. Why is code inside JSON harder for a model to write?
Host: Answer: it needs extra escaping of newlines and quotes.
[points Question 4 | What fixed the file path mistakes of the SWE-bench agent?]
Host: Question four. What fixed the file path mistakes of the SWE-bench agent?
Host: Answer: the tool was changed to always require absolute paths.

## Recap
[points Recap | Start with less, and measure | Pick the pattern by what you can predict | An agent needs ground truth, stops and a sandbox | Context: write, select, compress, isolate | Tools: design the ACI, then test it]
Host: Let's recap.
Host: Start with the simplest thing, and add steps only when they measurably help.
Host: An agent needs ground truth, stopping conditions, and a sandbox.
Host: For the context: write, select, compress, and isolate. Measure first.
Host: And design the tools like an interface, then test them with the model.
Host: Tell me: which tool of yours would you poka-yoke first?
Host: Thanks for watching Study notes explained. See you next time.
