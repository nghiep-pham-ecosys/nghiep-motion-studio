# Fact check: English for engineers: the four layers of an agent-ready simulation library

Reviewed-by: Pham Quoc Nghiep (approved in chat 2026-12-11; claims checked against sources by Claude Code)
Date: 2026-12-13
Narration: ba72cbadcac7

DRAFT for Nghiep's review (written by the lane on 2026-12-11, made two days ahead so the Tuesday 15/12 lesson has its
video): nothing below is ticked yet, so the gate's fact-check fails until a person checks each claim, ticks it and
writes their name after `Reviewed-by:`. What the video states as fact: the meaning of each word (the Vietnamese gloss
on screen), the IELTS test format it uses, and the story's numbers from the author's own public library
process-sim-lab. The narration hash is the one `motion-studio lesson` builds from `agent-layers.lesson.md`; a changed
lesson or builder makes it stale (the gate prints the new one). The lane checked every claim below on 2026-12-11:
process-sim-lab at `main` (1bc957d, the merge of pull request 39) was read and run again with python3 (`len(TOOL_SCHEMAS)`
is 10; `solve_week3(purge_fraction=0.2)` converges in 3 passes with Wegstein and 12 with plain substitution;
`python3 -m process_sim_lab.agent.evaluate` prints "25/25 cases passed"; the drum comes out at 0.20585 m by 0.82338 m);
the docs site https://nghiep-pham-ecosys.github.io/process-sim-lab/ returned HTTP 200; Wiktionary, the Python docs, the
MkDocs docs and ielts.org were fetched that day.

Changed from the study book: the section (15/12, EN morning) has the words (a), the script (b), a four-step demo answer
with two follow-ups (c) and a quiz (d). The lesson format needs IELTS Speaking and IELTS Writing Task 2, so these parts
are NEW TEXT written for the video and are NOT in the study book: the IELTS Speaking sample (Part 1, the Part 2 cue card
"something you built that helps other people learn" and its answer, which retells the demo and docs in plain words,
Part 3, the phrases) and the Writing Task 2 essay (test thoroughly or release early, 259 words) with its band 7 notes.
Please read them as new text. The first render planned 2015 s, over the gate's 1800 s, so the lesson was cut to
1703 s (planned): the script lost its last paragraph (the overflow fix: a 400-digit integer, invalid input, infinity as
a model error; that story is the 14/12 project video) and the list of error type names, and is now 163 words; the
demo answer lost the drum height, the Wegstein and plain-substitution counts (they stay in the script), the "25 cases"
line of the takeaway and "That's the next experiment"; the Part 2 answer lost its sentence on the three tables, and a
Part 3 answer one sentence. Edits so each sentence fits one subtitle cue: the script opens "Today, I'll walk you
through the agent layer of my simulation library."; "At the bottom are the unit operations, like reactors and a flash
drum."; "Each operation has a JSON Schema, so the agent sees ten tools" became "Each operation is a tool with a JSON
Schema. The agent sees ten tools." (the 10 tools include the Antoine and flowsheet tools, not only unit operations).
The demo answer no longer reads the address and port aloud ("I open the demo on my own machine"), and "Last, a bad
call" became "Last, I show a bad call in Python. A heat exchanger with a negative coefficient comes back as invalid
input." because the web form solves the flowsheet only; the heat-exchanger call goes through `run_tool`. The Anki
example of "to listen on" says "the local address" instead of the digits. The second follow-up ("Why is the demo local
only?"), the quiz, the schedule, the voice-mode prompt and the listening item are not part of the video. One builder
line ("Repeat each phrase in the pause: ...", the shadowing intro, not lesson text) still takes two subtitle cues.

Listening item for the day (from the study book, not in the video; checked 2026-12-11): BBC Learning English, 6 Minute
English "Learning from different generations" (12/11/2026), MP3
http://open.live.bbc.co.uk/mediaselector/6/redir/version/2.0/mediaset/audio-nondrm-download-rss-low/proto/http/vpid/p0pmkqml.mp3
(HTTP 200 after redirects, audio/mpeg, 3,371,881 bytes); its page
https://www.bbc.co.uk/learningenglish/english/features/6-minute-english_2026/ep-261112 did not answer from the lane
machine (open it in Chrome). Talk: Andrej Karpathy, "[1hr Talk] Intro to Large Language Models", minutes 15-30,
https://www.youtube.com/watch?v=zjkBMFhNj_g (YouTube oEmbed returned the title and author).

Source for the story: process-sim-lab https://github.com/nghiep-pham-ecosys/process-sim-lab at 1bc957d: `docs/agent.md`,
`docs/demo.md`, `mkdocs.yml`, `src/process_sim_lab/agent/runner.py`, and pull requests 36-39 (called "the library"
below).

- [x] a tool runner: the layer that checks a tool call's arguments, then calls the operation ("lớp chạy tool (kiểm đối số rồi gọi phép tính)") - source: the library, docs/agent.md ("`run_tool(name, arguments)` checks the arguments against the schema, calls the operation and returns plain JSON")
- [x] to raise (an exception): to throw an error in code ("ném lỗi") - source: https://en.wiktionary.org/wiki/raise ("(programming, transitive) To instantiate and transmit (an exception, by throwing it, or an event)") and docs/agent.md ("It never raises for a bad call")
- [x] a structured error: an error returned as data, with its type and the path of the bad field ("lỗi có cấu trúc (loại lỗi + đường dẫn trường)") - source: the library, docs/agent.md ("a bad call comes back as a structured error of type ...") and runner.py (`_error(tool, kind, message, **details)`; invalid_input lists issues with a path)
- [x] an evaluation case: a fixed test input with an expected value ("ca đánh giá") - source: the library, docs/agent.md ("Twenty-five evaluation cases are fixed tool calls with expected values, each with its source and tolerance")
- [x] a tolerance: the allowed deviation from an expected value ("sai số cho phép") - source: https://en.wiktionary.org/wiki/tolerance ("The variation or deviation from a standard, especially the maximum permitted variation in an engineering measurement") and docs/agent.md
- [x] to wrap: to put a layer around something that makes it available another way ("bọc (một lớp ngoài)") - source: https://en.wiktionary.org/wiki/wrap ("(computing, transitive) To make functionality available through a software wrapper") and docs/agent.md ("An MCP server wraps the same runner")
- [x] a pass: one run through a repeated process, one iteration ("một lượt lặp") - source: https://en.wiktionary.org/wiki/pass ("(computing) A run through a document as part of a translation, compilation or reformatting process") and the library run (`solve_week3` iterations: 3 with Wegstein, 12 with plain substitution); the Wiktionary sense is close but not exact, the lesson uses "pass" as the library's docs do ("passes, residual per pass" in docs/demo.md)
- [x] to listen on (an address): to accept network connections on an address ("nhận kết nối trên một địa chỉ") - source: docs/demo.md ("it listens on 127.0.0.1") and https://docs.python.org/3/library/socket.html (`socket.listen`: "Enable a server to accept connections")
- [x] a strict build: a build that treats warnings as errors ("build nghiêm (cảnh báo cũng là lỗi)") - source: https://www.mkdocs.org/user-guide/configuration/ (strict: "Set to true to halt processing when a warning is raised") and the library's mkdocs.yml (`strict: true`)
- [x] to overflow: to exceed the range a number type can hold ("tràn số") - source: https://en.wiktionary.org/wiki/overflow ("(computing, ambitransitive) To (cause to) exceed the available numeric range") and pull request 39 ("an int too large for a float is a schema issue with its path (no more `OverflowError`)")
- [x] IELTS Speaking Part 2: one minute to prepare, then about two minutes of speaking (the video says "You have one minute to prepare. You can make notes.") - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-speaking ("You have one minute to prepare your talk, and the examiner will give you a pencil and paper to make notes"; "keep talking for 2 minutes")
- [x] IELTS Writing Task 2: at least 250 words in about 40 minutes (the sample has 259 words, counted on 2026-12-11; the video does not state the count) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing ("You need to write at least 250 words in about 40 minutes")
- [x] The writing criteria named on screen (task response, coherence, lexical resource, grammar) - source: https://ielts.org/take-a-test/test-types/ielts-academic-test/ielts-academic-format-writing ("Task achievement/response", "Coherence and cohesion", "Lexical resource", "Grammatical range and accuracy")
- [x] The library is open source and its agent layer has four layers: unit operations with JSON Schemas, the tool runner, the MCP server, and a web demo plus a docs site - source: the library (MIT licence in the repository; docs/agent.md: "Every operation is a tool with a JSON schema", `run_tool`, "An MCP server wraps the same runner"; docs/demo.md; the docs site); "four layers" is the study book's framing of these parts
- [x] Unit operations named: reactors and a flash drum - source: docs/agent.md tool table (`cstr`, `pfr` "isothermal first-order reactor", `flash_drum`)
- [x] Each operation is a tool with a JSON Schema; the agent sees ten tools - source: docs/agent.md ("Every operation is a tool with a JSON schema"; the table lists 10 tool names) and `len(TOOL_SCHEMAS)` = 10 at 1bc957d (run 2026-12-11)
- [x] The runner checks the arguments against the schema, runs the operation, returns plain JSON and never raises - source: docs/agent.md ("checks the arguments against the schema, calls the operation and returns plain JSON. It never raises for a bad call")
- [x] A bad call comes back as one of four error types (the script no longer names them; they are unknown tool, invalid input, model error and convergence error) - source: docs/agent.md ("structured error of type `unknown_tool`, `invalid_input`, `model_error` or `convergence_error`") and runner.py (the four constants)
- [x] The MCP server wraps the same runner, so any MCP client can list and call every tool - source: docs/agent.md ("An MCP server wraps the same runner, so any MCP client can list and call every tool")
- [x] The demo solves a flowsheet with a recycle loop and shows three tables (script and demo answer: "The demo solves a flowsheet with a recycle loop"; "I press Solve and get three tables") - source: docs/demo.md ("a CSTR, a flash drum and a purged vapour recycle"; "press **Solve**, and read three tables: every stream, the sizing of every unit, and the convergence of the tear loop")
- [x] With the default values Wegstein converges in three passes and plain substitution needs twelve - source: docs/demo.md (`solve_week3(purge_fraction=0.2, method="wegstein")` ... `iterations` 3) and a run on 2026-12-11 (`method="direct"`: 12 iterations); the study book's run on 2026-12-10 gave the same
- [x] Twenty-five evaluation cases, each with a source and a tolerance, all pass with no model call - source: docs/agent.md ("Twenty-five evaluation cases ... each with its source and tolerance"; "No LLM is called by the library or its tests") and `python3 -m process_sim_lab.agent.evaluate` ("25/25 cases passed", run 2026-12-11)
- [x] Demo answer, context: a small Python library for chemical process simulation, built for agents from the start; every model states its equations and its source - source: the library README ("A small lab for chemical process and equipment simulation, built step by step with agentic AI in mind"; "every model states its equations, assumptions and source, and is tested against a known answer") and the study book section (c)
- [x] Demo answer: with the default values the drum is 0.206 m across ("zero point two oh six metres"), the same as the hand calculation in the docs - source: docs/demo.md ("With the default values the answer is the hand derivation of the worked example: ... drum D = 0.206 m and H = 0.823 m") and a run on 2026-12-11 (diameter 0.20585 m)
- [x] Demo answer: a heat exchanger with a negative coefficient (the overall heat-transfer coefficient U) comes back as invalid input - source: docs/agent.md (the `overall_u: -500.0` example asserts `invalid_input`) and a run on 2026-12-11 (`invalid_input`)
- [x] Demo answer, takeaway: the agent layer is tested without an agent; the limit is that how well a model uses the tools is not measured yet - source: docs/agent.md ("No LLM is called by the library or its tests") and pull request 39 (no model call); the limit is the study book's own statement
- [x] Follow-up answer (an exception may never reach the model; a structured error names the bad field so the model can read it and fix it; it lets you count error types) is the study book's answer, split into shorter sentences - source: the study book section (c); a design rationale, read as opinion
- [x] The Part 2 answer is NEW TEXT that retells the demo in plain words: a web page for the library, no code needed, a form, one button, three tables; checked against a hand calculation; twenty-five fixed test cases that all pass; runs only on your own machine, a teaching tool - source: docs/demo.md ("to try the library without writing code"; "press **Solve**, and read three tables"; "the answer is the hand derivation of the worked example"; "The demo runs on your machine only"), docs/agent.md (25 cases); read as new text
- [x] The Part 1 and Part 3 answers, the band 7 phrases, the essay and its notes are NEW TEXT with no facts to check (general opinions and examples) - source: none; read as new text
