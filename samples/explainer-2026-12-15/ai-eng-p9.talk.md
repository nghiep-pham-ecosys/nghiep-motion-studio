<!-- Talk file of the narrated explainer for the lab-to-prod post 2026-12-16-ai-eng-p9 (the copy next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/explainer-2026-12-15/2026-12-16-ai-eng-p9 --talk samples/explainer-2026-12-15/ai-eng-p9.talk.md -->
Title: Lab to Prod: a mock that hides an agent loop bug
Job: en-2026-12-15-ai-eng-p9-explainer
Lang: en
Narrator: Nghiep | @host

## Intro
[image image.png | The post of the day]
Host: Hello, and welcome to Lab to Prod.
Host: Today I open one post, and the work behind it.
Host: The voice you hear is my own voice, cloned by a local AI model.
Host: The post is called: a mock that hides an agent loop bug.
Host: It is part 9 of my AI Engineering notes.
Host: The card compares two mocks, in a toy example with two tools.
Host: The first mock asks for every tool in turn one.
Host: The loop ends in 2 turns, and a buggy loop passes.
Host: The second mock asks for one pending tool per turn.
Host: That takes 3 turns, and the buggy loop is caught.
Host: The headline: make the mock need two rounds.
[points Today | What an agent loop does | Why I test it with a mock | A loop that works, and a loop with a bug | Why the first mock hides the bug | The multi-step mode | What the mock cannot tell you]
Host: Here is the plan.
Host: First, what an agent loop does, and why I test it with a mock.
Host: Then two loops: one that works, and one with a common bug.
Host: Then why the first mock hides that bug.
Host: Then the multi-step mode that shows it.
Host: And at the end, what the mock cannot tell you.

## The agent loop
[flow An agent loop | model -> tool request -> your code runs the tool -> result goes back -> model]
Host: An AI agent works in turns.
Host: The model asks for a tool. It does not run the tool itself.
Host: Your code runs the tool, and sends the result back.
Host: Then the model decides: ask again, or answer.
[points stop_reason | tool_use: the model wants a tool | end_turn: the model is done | So the loop reads stop_reason after every reply | source Claude docs: Stop reasons]
Host: How does your code know which one it is?
Host: Every reply carries a stop reason.
Host: Tool use means: run this tool, then come back to me.
Host: End turn means: I am done, here is the answer.
Host: So a correct loop reads the stop reason after every reply.
Host: While it says tool use, the loop goes round again.

## Testing it with a mock
[points Why a mock | The course repo: claude-for-everyone-vi | Its exercises run offline | Against a mock of the model API | source post.md]
Host: Now, how do you test a loop like that?
Host: My course repo is called claude-for-everyone-vi.
Host: Its exercises run offline, against a mock of the model API.
Host: So there is no network, and no API call to pay for.
Host: And its replies are predictable, so a test can check them.
[points The default mock | Turn one: asks for every tool at once | Sees tool results: answers | Any agent loop finishes in 2 turns | source post.md]
Host: By default, that mock does something simple.
Host: In the first turn, it asks for every tool at once.
Host: As soon as it sees tool results, it answers.
Host: So any agent loop finishes in 2 turns.
Host: That looks fine. But it means one thing is never tested.
Host: The loop never goes round a second time.

## The toy script
[code mock_turns.py 18-25 | mock_turns.py: the mock]
Host: To show why that matters, I wrote a toy script for the post.
Host: Here is its mock. It has two tools: air quality, and local time.
Host: First it looks at which tools were already called.
Host: The rest are still to do.
Host: In multi-step mode, it asks for the first tool still to do.
Host: In default mode, it asks for both tools at once.
Host: And when nothing is left to ask, it answers, with end turn.
[code mock_turns.py 28-36 | mock_turns.py: a loop that works]
Host: Here is a loop that works.
Host: It calls the mock, and reads the stop reason.
Host: If the stop reason is not tool use, the loop is finished.
Host: Otherwise it adds the request and the result to the messages.
Host: And it goes round again.
Host: There is also a cap of 10 turns, so it can never run forever.
[output mock_turns.expected 1 | python mock_turns.py: the default mock]
Host: With the default mock, this loop takes 2 turns.
Host: One round with both tools, then the answer.
Host: It ends with end turn, as it should.

## A common bug
[code mock_turns.py 39-44 | mock_turns.py: a loop with a bug]
Host: Now the loop with a bug.
Host: It calls the mock once, and handles the tool request.
Host: Then it calls the mock a second time.
Host: And it treats that second reply as the final answer.
Host: It never looks at the stop reason.
Host: So it can handle one round of tools, and no more.
Host: It is an easy bug to write, because the first demo works.
[output mock_turns.expected 2 | python mock_turns.py: the default mock]
Host: Now test it with the default mock.
Host: The second reply has the stop reason end turn.
Host: So the buggy loop returns a real answer, and the test passes.
Host: The bug is there, but this mock can never show it.
[points Why the test stays green | The mock asks for everything in turn one | The second reply is always the answer | The broken path is never taken | source post.md]
Host: Why does the test stay green?
Host: Because the mock asks for everything in turn one.
Host: The second reply is always the answer.
Host: So the path that is broken is never taken.
Host: The test is not wrong. It just takes the easy road.

## The multi-step mode
[points The fix: multi_step | Each turn: one tool with no result yet | In the order of the tools list | Answers only when every tool has a result | source post.md]
Host: In November, I added a multi-step mode to the course mock.
Host: Each turn, the mock asks for one tool that has no result yet.
Host: It follows the order of the tools list.
Host: And it answers only when every tool has a result.
[output mock_turns.expected 3 | python mock_turns.py: multi_step=True]
Host: Back to the toy script, with multi-step switched on.
Host: The loop that works now takes 3 turns.
Host: First air quality. Then local time. Then the answer.
Host: It still ends with end turn. So the good loop passes.
[output mock_turns.expected 4 | python mock_turns.py: multi_step=True]
Host: And the buggy loop?
Host: Its second reply now has the stop reason tool use.
Host: The mock is still asking for a tool.
Host: But the buggy loop returns that reply as the final answer.
Host: Now a test can see the bug.
[points Same buggy loop, two mocks | Default mock: end_turn, the bug passes | multi_step: tool_use, the bug shows | source mock_turns.expected]
Host: Put the two side by side.
Host: The same buggy loop, and not one line of it changed.
Host: With the default mock, the bug passes.
Host: With the multi-step mock, the bug shows.
Host: Only the test became stricter.

## The merged work
[points The course test checks both modes | Default: 2 turns, both tools in one round | Multi-step: 3 turns, one tool per round | source post.md]
Host: The course has real tests for this, not only the toy.
Host: One test checks the default mode: 2 turns, both tools in one round.
Host: Another checks multi-step mode: 3 turns, one tool per round.
Host: So the old behaviour stays, and the new one is opt-in.
[points The merged work | claude-for-everyone-vi, commit 81d3b15, merged 2026-11-18 | A mode that asks for one pending tool per turn | So an agent loop runs without the API | source work.yaml (cfe-multistep-mock)]
Host: This is the merged work behind the post.
Host: It went in on the eighteenth of November.
Host: The mock can ask for one pending tool per turn.
Host: So a full agent loop runs without the API.

## What the mock cannot tell you
Short: What a mock cannot tell you about your agent | The mock tests my loop, not the model, and a turn cap is a safety stop, not the finish line. | Mock chỉ kiểm vòng lặp của tôi, không kiểm model; giới hạn số lượt là chốt an toàn, không phải đích.
[points The limit | The mock picks tools in list order | A real model may ask for several at once, in any order | The mock tests my loop, not the model | source post.md]
Host: Now the honest limit.
Host: The mock picks tools in list order, one by one.
Host: A real model may ask for several tools at once, in any order.
Host: So the mock tests my loop. It does not test the model.
Host: That is one more reason to test both modes.
Host: One mode sends several tools in one round. The other needs several rounds.
Host: A real agent has to handle both.
[points A turn cap is not the finish line | Finished: the stop_reason says so | Turn cap: a safety stop | Hitting the cap is a problem to report | source post.md]
Host: One more thing: the turn cap.
Host: A cap is useful. It stops a loop that never ends.
Host: But it is a safety stop, not the finish line.
Host: The work is done when the stop reason says so.
Host: In the toy loop, hitting the cap raises an error.
Host: It does not return half an answer as if it were finished.

## The lesson
Short: Give your agent mock a task with two rounds | Give the mock a task that needs more than one round, and treat only the stop reason as done. | Cho mock một việc cần hơn một vòng, và chỉ coi stop_reason là tín hiệu xong.
[points The lesson | Give the mock a task that needs more than one round | Treat only stop_reason as done | Keep a turn cap as a safety stop | Ask: which path does this test never take?]
Host: So what is the lesson?
Host: Give your mock a task that needs more than one round.
Host: Treat only the stop reason as done.
Host: Keep a turn cap, but only as a safety stop.
Host: And for any green test, ask: which path does it never take?

## Recap
[points Recap | Default mock: every tool in turn one, 2 turns | A loop that ignores stop_reason passes | multi_step: one pending tool per turn, 3 turns | The same loop is caught | The mock tests the loop, not the model]
Host: Let's recap.
Host: A mock that asks for every tool in turn one needs only one round.
Host: A loop that ignores the stop reason passes that test.
Host: With two tools, a mock that asks for one per turn needs two rounds.
Host: And the same loop is caught.
Host: Tell me: how do you test the multi-step path of your agent?
Host: Thanks for watching Lab to Prod. See you next time.
