<!-- Talk file of the narrated explainer for the lab-to-prod post 2026-12-09-ai-eng-p6 (the copy next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/explainer-2026-12-09/2026-12-09-ai-eng-p6 --talk samples/explainer-2026-12-09/ai-eng-p6.talk.md -->
Title: Lab to Prod: two kinds of MCP tool errors
Job: en-2026-12-09-ai-eng-p6-explainer
Lang: en
Narrator: Nghiep | host.png

## Intro
[image image.png | The post of the day]
Host: Hello, and welcome to Lab to Prod.
Host: Today I open one post, and the work behind it.
Host: The voice you hear is my own voice, cloned by a local AI model.
Host: The post is called: two kinds of MCP tool errors.
Host: It is part 6 of my AI Engineering notes.
Host: The card is a table. It shows four ways a tool call can fail.
Host: An unknown tool is a protocol error, -32602.
Host: The other three are tool results, with isError set to true.
Host: Invalid input, a model error, and a loop that did not converge.
Host: The headline: let the model see the fixable errors.
[points Today | What MCP is, in one minute | Two error paths in the specification | The server: where each failure goes | Five error cases in the evaluation set | The limits]
Host: Here is the plan.
Host: First, MCP in one minute.
Host: Then the two ways a failed call can come back.
Host: Then the server code, and the five error cases that test it.
Host: And at the end, what is not tested yet.

## MCP in one minute
[points MCP in one minute | A server lists its tools, each with a JSON schema | The model picks a tool; the client sends the call | The server runs it and replies | The messages are JSON-RPC]
Host: MCP is the Model Context Protocol.
Host: It is a standard way to give tools to a model.
Host: A server lists its tools, each with a JSON schema for its arguments.
Host: The model picks a tool, the client sends the call, and the server runs it.
Host: The messages are JSON-RPC, a small request and reply format.
Host: So far so good. But what if the call goes wrong?
Host: That is today's post. A wrong call should come back in a way the model can use.

## The trap
[points The trap | Python SDK 2.x, a low-level tool handler | It raises an exception for every bad call | The client gets a JSON-RPC protocol error | The model may never see it | source post.md]
Host: The post opens with a trap.
Host: Take the Python SDK 2.x, and a low-level tool handler.
Host: The handler raises an exception for every bad call.
Host: That sounds normal. A bad call is an error, after all.
Host: But then the client gets a JSON-RPC protocol error.
Host: And the model may never see it.
Host: So the model cannot fix the call, because it never reads the reason.
Host: The post also notes that SDK 1.x returned an isError result instead.

## Two error paths
[points Two error paths in the MCP specification | **Protocol error:** a JSON-RPC error, for example an unknown tool | **Tool execution error:** a normal result with isError true | For invalid input and business logic failures | Clients should pass these to the model]
Host: The specification has two error paths.
Host: A protocol error is a JSON-RPC error. It is for problems like an unknown tool.
Host: A tool execution error is a normal result, with isError set.
Host: It is for invalid input, and for business logic failures.
Host: In a simulation library, business logic can fail too.
Host: A heat exchanger with a temperature cross, for example.
Host: Or a recycle loop that did not converge.
Host: Clients should pass those results to the model, so it can correct the call.
Host: So the split comes down to one question. Can the model fix it?

## The work
[points The work behind the post | **PR #36:** an MCP server around the tool runner | Every tool with its JSON schema | Built on the official MCP Python SDK, an optional extra | **PR #37:** the evaluation set grows from 11 to 25 cases | source work.yaml]
Host: The work behind the post is two merged pull requests in process-sim-lab.
Host: That is my small process simulation library. It already had a tool runner.
Host: The first pull request put an MCP server around that runner.
Host: It lists every tool with its JSON schema, and hands each call to the runner.
Host: It is built on the official MCP Python SDK, as an optional extra.
Host: A client test builds the week-3 flowsheet through the server.
Host: The second pull request grew the evaluation set from 11 to 25 cases.
Host: And a case can now expect a structured error, instead of a number.

## The server
[code mcp_server.py 8-14 | mcp_server.py: what the module says]
Host: Here is the top of mcp_server.py.
Host: A success comes back with isError false, and the runner's JSON.
Host: A failure comes back with isError true, and the error type inside.
Host: Invalid input, a model error, or a recycle loop that does not converge.
Host: So the model sees the runner's error, and can correct the call.
Host: An unknown tool name is a protocol error, -32602, invalid params.
[code mcp_server.py 111-120 hl 113-115 | mcp_server.py: the call handler]
Host: Here is where that happens, in the call handler.
Host: First it runs the call through the runner.
Host: If the tool is unknown, it raises an MCP error with code -32602.
Host: The known tool names go with it, in the error's data.
Host: Every other outcome becomes a tool result.
Host: It carries the text, the structured content, and isError.
Host: The model reads that result like any other answer.

## What the model is told
[code mcp_server.py 42-48 | mcp_server.py: the server's instructions]
Host: Before any call, the server introduces itself to the client.
Host: These instructions are part of what the model can read.
Host: Every quantity is in SI units, and each schema states the unit of every field.
Host: Each schema also carries one example input.
Host: And the last sentence prepares the model for failure.
Host: A failed call returns is_error, with the runner's error type.
Host: Invalid input comes with the path of each bad field.
Host: Or a model error, or a convergence error.
Host: So the model knows the error types before it makes its first call.
[code mcp_server.py 53-61 | mcp_server.py: the tool listing]
Host: And here is the tool listing.
Host: Every runner tool becomes an MCP tool: a name, a description and an input schema.
Host: The input schema is a deep copy of the runner's schema.
Host: So a client cannot change the runner's copy by accident.
Host: The same schemas that check a call also tell the model how to make it.

## Five error cases
[code error_split.py 18-24 | error_split.py: the split in seven lines]
Host: The post comes with a small script. It needs only the Python standard library.
Host: It is a toy, written fresh for the note. Here is the whole idea.
Host: If the runner says ok, return a result with isError false.
Host: If the tool is unknown, return a protocol error, -32602.
Host: Everything else is a result with isError true.
[output error_split.expected 1-5 hl 1 | python error_split.py]
Host: The script runs the five error cases of the evaluation set, cases 21 to 25.
Host: Case 21 is an unknown tool. That one is the protocol error.
[output error_split.expected 1-5 hl 2-5 | python error_split.py]
Host: Case 22 has a missing field and a negative volume. Invalid input.
Host: Case 23 is an exchanger with a temperature cross. A model error.
Host: Case 24 gives the reflux twice. Another model error.
Host: And case 25 is a loop not converged in 100 passes. A convergence error.
Host: All four come back as tool results, with isError true.

## The cases themselves
[code 22-error-invalid-input.json 1-4 | evals/cases/22-error-invalid-input.json]
Host: Here is what one of those cases looks like.
Host: Case 22 is a reactor call with the reactant missing, and a negative volume.
Host: It names the unit test the expected answer comes from.
[code 22-error-invalid-input.json 22-37 hl 22 | evals/cases/22-error-invalid-input.json: what it expects]
Host: It expects the error type invalid input, and the path of each bad field.
Host: Dollar dot reactant: required field is missing.
Host: And dollar dot volume: must be greater than 0.
Host: So the model gets something it can act on. It knows which two fields to fix.
[code 23-error-model-temperature-cross.json 1-4 | evals/cases/23-error-model-temperature-cross.json]
Host: Case 23 is the model error.
Host: The schema accepts the call, but the exchanger cannot work.
Host: The cold stream would leave hotter than the hot stream comes in.
Host: The input is valid, and the physics says no.
Host: That is a business logic failure, so it is a tool result too.
[chart The evaluation set | max 25 | Cases before = 11 (11) | Cases after = 25 (25) | Expect an error = 5 (5) | note All 25 pass | source work.yaml (psl-evals-25) and post.md]
Host: The set now has 25 cases, up from 11.
Host: 5 of the new ones expect an error, not a number.
Host: One unknown tool, one invalid input, two model errors, one convergence error.
Host: And 25 out of 25 pass.

## The limits
[points The limits | The 25 cases call the runner directly | Only the client tests go through the server | Not tested: whether a model recovers from these errors | source post.md]
Host: Is the error path proven, then? Not all of it.
Host: The 25 cases call the runner directly.
Host: Only the client tests go through the server.
Host: And the big question is not tested here.
Host: Does a model actually recover from these errors?
Host: The errors are right. Whether the model uses them is still open.
Host: That is the next experiment.
[points The lesson | Decide which failures a model can fix | Return them as tool results | Test them like answers]
Host: So the lesson of the post has three parts.
Host: Decide which failures a model can fix.
Host: Return them as tool results.
Host: And test them like answers.

## Recap
[points Recap | MCP has two error paths: protocol error and isError result | Unknown tool: protocol error -32602 | Invalid input, model error, no convergence: isError true | 5 of 25 evaluation cases expect an error | 25/25 pass; a model's recovery is not tested yet]
Host: Let's recap.
Host: MCP has two error paths: a protocol error, and a result with isError.
Host: An unknown tool is a protocol error, -32602.
Host: Invalid input, a model error, or no convergence come back as results.
Host: So the model can read them, and fix the call.
Host: 5 of the 25 evaluation cases now expect an error. All 25 pass.
Host: The script is next to the post. Run it, and add a sixth case.
Host: And tell me: when a tool call fails in your agents, does the model see the error?
Host: Thanks for watching Lab to Prod. See you next time.
