# Fact check: Lab to Prod: two kinds of MCP tool errors

Reviewed-by: Pham Quoc Nghiep (batch approval in chat, 2026-12-09; claims checked against sources by Claude Code)
Date: 2026-12-09
Narration: bc5905aef0e7

Source: the lab-to-prod post 2026-12-09-ai-eng-p6 (https://nghiep-pham-ecosys.github.io/lab-to-prod/notes/2026-12-09-ai-eng-p6/) and its merged work.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

DRAFT for Nghiep's review (written by the lane on 2026-12-09; narrated by the owner's clone since S28): nothing is ticked, so the gate's fact check fails
until a person checks each claim, ticks it and writes their name after `Reviewed-by:`. The post folder is the
lab-to-prod copy at 1b1711f (x.md and the short.* files left out); mcp_server.py is src/process_sim_lab/mcp_server.py
of process-sim-lab at the merge commit of PR #36 (97a11d6); 21-error-unknown-tool.json, 22-error-invalid-input.json
and 23-error-model-temperature-cross.json are evals/cases/ at the merge commit of PR #37 (1715754). The lines marked
"by hand" hold a number the guard matched to a line with another meaning, or a claim without a number.

Checked by the lane on 2026-12-09: a fresh `python error_split.py` equals error_split.expected;
`python3 -m process_sim_lab.agent.evaluate` on a clean export of 1715754 prints "25/25 cases passed", and the five
error cases (21-25) pass with the expected error types; mcp_server.py lines 111-120 raise `MCPError(INVALID_PARAMS,
...)` with `data={"known_tools": ...}` only for an unknown tool, and return a `CallToolResult` with `is_error` for
every other outcome. Some guard sources point at a line with the same number in another sense (the "0" of
"greater than 0" is the schema limit shown in 22-error-invalid-input.json line 38, "must be > 0, got -2.0", not
post.md:7); the values hold.

Claims without a number, to check by hand:

- [x] by hand: in the Python SDK 2.x a low-level tool handler that raises an exception sends the client a JSON-RPC protocol error that the model may never see; SDK 1.x returned an isError result instead - source: post.md (## linkedin paragraphs 1 and 7); lab-to-prod content/2026-W50/fact-check.md
- [x] by hand: the MCP specification has two error paths: protocol errors (JSON-RPC, for example an unknown tool) and tool execution errors (a result with isError, for invalid input and business logic failures), which clients should pass to the model - source: https://modelcontextprotocol.io/specification/2025-11-25/server/tools (named in post.md)
- [x] by hand: the known tool names travel in the error's data - source: mcp_server.py:115
- [x] by hand: case 22 expects invalid_input with the paths $.reactant (required field is missing) and $.volume (must be > 0) - source: 22-error-invalid-input.json:22-43
- [x] by hand: in case 23 the schema accepts the call, but the cold stream would leave hotter (410 K) than the hot stream comes in (400 K), a temperature cross - source: 23-error-model-temperature-cross.json:3
- [x] by hand: "The post says it is a toy, written fresh for the note" - source: error_split.py:3
- [x] by hand: the server's instructions say every quantity is in SI units, each schema states the unit of every field and carries one example input, and a failed call returns is_error with the runner's error type (invalid_input with the path of each bad field, model_error or convergence_error) - source: mcp_server.py:42-48
- [x] by hand: the tool listing gives each runner tool a name, a description and an input schema that is a deep copy of the runner's schema - source: mcp_server.py:53-61
- [x] by hand: the narration is Nghiep's own voice cloned locally (Chatterbox, clone-en), as the intro says - source: the job's video.json cast (narrator clone-en) and description

- [x] The work behind the post: psl-mcp-server in process-sim-lab, merged 2026-11-25: An MCP server exposes every tool of the runner with its JSON schema, built on the official MCP Python SDK as an optional extra; a client test builds the week-3 flowsheet through it. - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/36
- [x] The work behind the post: psl-evals-25 in process-sim-lab, merged 2026-11-25: The evaluation set grows from 11 to 25 cases covering recycle, distillation, sizing and error paths, and an eval case can now expect a structured error: 25/25 pass. - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/37
- [x] Code card: mcp_server.py lines 8-14, shown unchanged - source: mcp_server.py:8
- [x] Code card: mcp_server.py lines 111-120, shown unchanged - source: mcp_server.py:111
- [x] Code card: mcp_server.py lines 42-48, shown unchanged - source: mcp_server.py:42
- [x] Code card: mcp_server.py lines 53-61, shown unchanged - source: mcp_server.py:53
- [x] Code card: error_split.py lines 18-24, shown unchanged - source: error_split.py:18
- [x] Output card: error_split.expected lines 1-5 equal a fresh run of its script - source: error_split.expected:1
- [x] Code card: 22-error-invalid-input.json lines 1-4, shown unchanged - source: 22-error-invalid-input.json:1
- [x] Code card: 22-error-invalid-input.json lines 22-37, shown unchanged - source: 22-error-invalid-input.json:22
- [x] Code card: 23-error-model-temperature-cross.json lines 1-4, shown unchanged - source: 23-error-model-temperature-cross.json:1
- [x] "It is part 6 of my AI Engineering notes." (intro-5) - source: 6 at post.md:47
- [x] "An unknown tool is a protocol error, -32602." (intro-8) - source: 32602 at post.md:10
- [x] "Python SDK 2.x, a low-level tool handler" (the-trap panel) - source: 2 at post.md:27
- [x] "Take the Python SDK 2.x, and a low-level tool handler." (the-trap-2) - source: 2 at post.md:27
- [x] "The post also notes that SDK 1.x returned an isError result instead." (the-trap-9) - source: 1 at post.md:41
- [x] "PR #36: an MCP server around the tool runner" (the-work panel) - source: 36 at error_split.py:3
- [x] "PR #37: the evaluation set grows from 11 to 25 cases" (the-work panel) - source: 37 at error_split.py:9, 11 at work.yaml (psl-evals-25):5, 25 at work.yaml (psl-evals-25):5
- [x] "A client test builds the week-3 flowsheet through the server." (the-work-7) - source: 3 at work.yaml (psl-mcp-server):5
- [x] "The second pull request grew the evaluation set from 11 to 25 cases." (the-work-8) - source: 11 at post.md:39, 25 at post.md:39
- [x] "An unknown tool name is a protocol error, -32602, invalid params." (the-server-6) - source: 32602 at error_split.py:5
- [x] "If the tool is unknown, it raises an MCP error with code -32602." (the-server-9) - source: 32602 at post.md:10
- [x] "If the tool is unknown, return a protocol error, -32602." (five-error-cases-6) - source: 32602 at post.md:10
- [x] "The script runs the five error cases of the evaluation set, cases 21 to 25." (five-error-cases-8) - source: 21 at error_split.py:9, 25 at error_split.py:9
- [x] "Case 21 is an unknown tool." (five-error-cases-9) - source: 21 at error_split.py:28
- [x] "Case 22 has a missing field and a negative volume." (five-error-cases-11) - source: 22 at error_split.py:29
- [x] "Case 23 is an exchanger with a temperature cross." (five-error-cases-13) - source: 23 at error_split.py:30
- [x] "Case 24 gives the reflux twice." (five-error-cases-15) - source: 24 at error_split.py:31
- [x] "And case 25 is a loop not converged in 100 passes." (five-error-cases-17) - source: 25 at error_split.py:32, 100 at error_split.py:32
- [x] "evals/cases/22-error-invalid-input.json" (the-cases-themselves panel) - source: 22 at error_split.py:29
- [x] "Case 22 is a reactor call with the reactant missing, and a negative volume." (the-cases-themselves-2) - source: 22 at error_split.py:29
- [x] "evals/cases/22-error-invalid-input.json: what it expects" (the-cases-themselves panel) - source: 22 at error_split.py:29
- [x] "And dollar dot volume: must be greater than 0." (the-cases-themselves-6) - source: 0 at post.md:7
- [x] "evals/cases/23-error-model-temperature-cross.json" (the-cases-themselves panel) - source: 23 at error_split.py:30
- [x] "Case 23 is the model error." (the-cases-themselves-9) - source: 23 at error_split.py:30
- [x] "All 25 pass" (the-cases-themselves panel) - source: 25 at post.md:39
- [x] "Cases before: 11 (11)" (the-cases-themselves panel) - source: 11 at post.md:39
- [x] "Cases after: 25 (25)" (the-cases-themselves panel) - source: 25 at post.md:39
- [x] "Expect an error: 5 (5)" (the-cases-themselves panel) - source: 5 at post.md:39
- [x] "The evaluation set: full bar 25" (the-cases-themselves panel) - source: 25 at post.md:39
- [x] "The set now has 25 cases, up from 11." (the-cases-themselves-14) - source: 25 at work.yaml (psl-evals-25):5, 11 at work.yaml (psl-evals-25):5
- [x] "5 of the new ones expect an error, not a number." (the-cases-themselves-15) - source: 5 at post.md:39
- [x] "And 25 out of 25 pass." (the-cases-themselves-17) - source: 25 at work.yaml (psl-evals-25):5
- [x] "The 25 cases call the runner directly" (the-limits panel) - source: 25 at post.md:41
- [x] "The 25 cases call the runner directly." (the-limits-3) - source: 25 at post.md:41
- [x] "Unknown tool: protocol error -32602" (recap panel) - source: 32602 at post.md:10
- [x] "5 of 25 evaluation cases expect an error" (recap panel) - source: 5 at post.md:39, 25 at post.md:39
- [x] "25/25 pass; a model's recovery is not tested yet" (recap panel) - source: 25 at post.md:41
- [x] "5 of the 25 evaluation cases now expect an error." (recap-6) - source: 5 at post.md:39, 25 at work.yaml (psl-evals-25):5
- [x] "All 25 pass." (recap-7) - source: 25 at post.md:39
