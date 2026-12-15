# Fact check: Lab to Prod: a mock that hides an agent loop bug

Reviewed-by: Nghiep Pham (approved 2026-12-15 after the narration fixes of #102; every claim re-checked against its source by an independent agent the same day)
Date: 2026-12-16
Narration: b263602790b8

Source: the lab-to-prod post 2026-12-16-ai-eng-p9 (https://nghiep-pham-ecosys.github.io/lab-to-prod/notes/2026-12-16-ai-eng-p9/) and its merged work.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

DRAFT for Nghiep's review (written by the lane on 2026-12-15; narrated by the owner's clone; the post goes out on
16/12, so its blog link answers from then): nothing is ticked, so the gate's fact check fails until a person checks
each claim, ticks it and writes their name after `Reviewed-by:`. The post folder is the lab-to-prod copy at 3f5c9ab
(x.md and the post's own Short left out). The lines marked "by hand" hold a claim the number guard cannot see (no
digits, or numbers said in words).

Checked by the lane on 2026-12-15: `python3 mock_turns.py` prints exactly `mock_turns.expected`; the course commit with
`git show 81d3b15` in the claude-for-everyone-vi clone (`shared/py/claude_vi/mock.py` and `tests/test_claude_vi.py`);
the W51 fact check in lab-to-prod (content/2026-W51/fact-check.md, section 2026-12-16-ai-eng-p9); and these pages,
fetched that day:

- Claude docs, "How tool use works": https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works
- Claude docs, "Stop reasons": https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons
- Claude docs, "Parallel tool use": https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use

New in the video and NOT in the post: the general description of an agent loop (the first section, checked against the
Claude docs above), the walk through mock_turns.py, and the closing question "which path does this test never take?".
Left out of the video: the thread lock of the same commit (8 worker threads in the work entry), a second idea.

- [x] The work behind the post: cfe-multistep-mock in claude-for-everyone-vi, merged 2026-11-18: the course's offline mock of the model API gains a multi-step mode that calls one pending tool per turn, so an agent loop runs without the API (and a lock for threads, not in the video); the video and its card say the mode "asks for" one pending tool per turn, because the mock requests a tool and the loop runs it - source: https://github.com/nghiep-pham-ecosys/claude-for-everyone-vi/commit/81d3b15df05e690019f89056d681c0e581320009
- [x] Code card: mock_turns.py lines 18-25 (the mock), shown unchanged - source: mock_turns.py:18
- [x] Code card: mock_turns.py lines 28-36 (a loop that works), shown unchanged - source: mock_turns.py:28
- [x] Code card: mock_turns.py lines 39-44 (a loop with a bug), shown unchanged - source: mock_turns.py:39
- [x] Output card: mock_turns.expected line 1 (default mock, the working loop: 2 turns, one round with both tools, end_turn) equals a fresh run - source: mock_turns.expected:1
- [x] Output card: mock_turns.expected line 2 (default mock, the buggy loop: stop_reason=end_turn) equals a fresh run - source: mock_turns.expected:2
- [x] Output card: mock_turns.expected line 3 (multi_step=True, the working loop: 3 turns, air_quality then local_time, end_turn) equals a fresh run - source: mock_turns.expected:3
- [x] Output card: mock_turns.expected line 4 (multi_step=True, the buggy loop: stop_reason=tool_use) equals a fresh run - source: mock_turns.expected:4
- [x] "It is part 9 of my AI Engineering notes." - source: post.md:41 ("Part 9 of my AI Engineering notes.") and the front matter (part: 9)
- [x] The card: a toy example with two tools; all tools in turn one, 2 turns, the buggy loop passes; one pending tool per turn, 3 turns, the buggy loop is caught; headline "Make the mock need two rounds" - source: post.md front matter (card rows, headline and image_alt) and image.png
- [x] By hand, the agent loop: the model asks for a tool and does not run it; your code runs it and sends the result back; then the model asks again or answers - source: https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works ("The model can't run your code, so every tool call is a round trip: the model asks, you execute, you report back, the model continues"); this is the case of tools that your own code runs
- [x] By hand, every reply carries a stop reason; tool_use means run the tool and come back, end_turn means done (the card's label reads "source Claude docs: Stop reasons") - source: https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons ("Every Messages API response includes a stop_reason field"; "tool_use: Claude is calling a tool"; "end_turn: Claude completed its response naturally"); the video names only these two of the values
- [x] By hand, a correct loop goes round while the stop reason is tool use - source: https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works ("while stop_reason == \"tool_use\", run the tools and continue the conversation")
- [x] By hand, the course repo is claude-for-everyone-vi; its exercises run offline against a mock of the model API, so no network and no paid call; the replies are predictable - source: post.md:26 ("runs its exercises offline, against a mock of the model API"), the W51 fact check (`CLAUDE_MOCK=1`, no network) and tests/test_claude_vi.py at 81d3b15 (the tests compare exact tool lists)
- [x] By default the mock asks for every tool at once and answers as soon as it sees tool results, so any agent loop finishes in 2 turns and never goes round a second time - source: post.md:24-26 ("The loop never runs a second round"; "Any agent loop finishes in 2 turns")
- [x] By hand, the toy mock: two tools, air quality and local time; it looks at the tools already called; multi-step asks for the first one still to do, the default asks for both, and with nothing left it answers with end_turn - source: mock_turns.py:15-25
- [x] The working loop: it calls the mock, finishes when the stop reason is not tool_use, else adds the request and the result to the messages and goes round; a cap of 10 turns - source: mock_turns.py:28-36 (max_turns=10)
- [x] With the default mock the working loop takes 2 turns: one round with both tools, then the answer - source: mock_turns.expected:1
- [x] By hand, the bug: the loop handles one round, calls the mock a second time and takes that reply as the final answer without reading stop_reason - source: mock_turns.py:39-44 and post.md:30 ("it handles one round of tool calls, then treats the next reply as the final answer without reading stop_reason")
- [x] By hand, "It is an easy bug to write, because the first demo works." - source: post.md:30 ("a common bug"); the reason is the narrator's reasoning
- [x] By hand, with the default mock the second reply is end_turn, so the bug passes; the broken path is never taken - source: mock_turns.expected:2 and post.md:32 ("Default mock: that reply is end_turn. The bug passes.")
- [x] By hand, in November the course mock gained a multi-step mode: each turn one tool with no result yet, in the order of the tools list, and an answer only when every tool has one - source: post.md:28 and the docstring of MockAnthropic at 81d3b15 (multi_step=True)
- [x] With multi-step on, the working loop takes 3 turns: air quality, local time, the answer; it still ends with end_turn - source: mock_turns.expected:3
- [x] By hand, with multi-step on, the buggy loop's second reply is tool_use: the mock still asks for a tool, but the loop returns that reply as final, so a test can see the bug - source: mock_turns.expected:4 and post.md:33 ("multi_step=True: that reply is tool_use. The bug shows.")
- [x] By hand, "The same buggy loop, and not one line of it changed." - source: mock_turns.py:47-50 (the same buggy_agent() runs with both modes)
- [x] The course tests check both modes: 2 turns with both tools in one round by default, 3 turns with one tool per round in multi-step mode; multi-step is off by default - source: post.md:28 and tests/test_claude_vi.py at 81d3b15 (test_multi_step_off_by_default: luot == 2; test_multi_step_calls_one_tool_per_turn: luot == 3)
- [x] The merged work panel: claude-for-everyone-vi, commit 81d3b15, merged 2026-11-18 ("the eighteenth of November" in the voice) - source: work.yaml (cfe-multistep-mock) and `git show 81d3b15` (committed 2026-11-18)
- [x] By hand, the limit: the mock picks tools in list order, a real model may ask for several at once, in any order; the mock tests the loop, not the model - source: post.md:35 and https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use ("By default, Claude may call multiple tools in a single response")
- [x] By hand, one mode sends several tools in one round, the other needs several rounds, and a real agent has to handle both - source: mock_turns.expected:1 and :3; the conclusion is the narrator's reasoning
- [x] By hand, a turn cap is a safety stop, not the finish line; in the toy loop, hitting the cap raises an error - source: post.md:37 ("keep a turn cap as a safety stop, not as the finish line") and mock_turns.py:36 (`raise RuntimeError("no end_turn")`)
- [x] The lesson: give the mock a task that needs more than one round; treat only stop_reason as done; keep a turn cap as a safety stop - source: post.md:37
- [x] Recap: default mock, every tool in turn one, 2 turns; a loop that ignores stop_reason passes; multi_step, one pending tool per turn, 3 turns (two rounds of tools, then the answer); the same loop is caught - source: post.md:26-33 and mock_turns.expected
- [x] By hand, the closing question "how do you test the multi-step path of your agent?" - source: post.md:39
