<!-- Talk file of the explainer for the lab-to-prod post 2026-12-08-ai-eng-p5 (the copy next to this file). -->
<!-- Build: just explainer samples/explainer-2026-12-08/2026-12-08-ai-eng-p5 --talk samples/explainer-2026-12-08/ai-eng-p5.talk.md -->
Title: Lab to Prod: a tool schema checks the range, not the unit
Job: en-2026-12-08-ai-eng-p5-explainer

## Intro {classroom}
Lan: Hello, and welcome to Lab to Prod. I'm Lan.
Minh: And I'm Minh. Today we open one post and the work behind it.
Lan: Both of our voices are AI voices, and the pictures are made with AI.
[image image.png | The post of the day]
Minh: The post is called: a tool schema checks the range, not the unit.
Lan: It is part 5 of the AI Engineering notes.
Lan: The card shows three calls to one tool, a small reactor model.
Minh: The first call has the right units. It is accepted.
Lan: The second has a negative volume. It is rejected, and the error names the field.
Minh: The third types the flow in litres per second. It is accepted too.
Lan: And the answer is wrong, with no error at all.
[points Today | What a tool schema is | The reactor tool and its schema | Three calls: what the validator catches | Why the unit goes in the description | The runner and ten evaluation cases]
Minh: So what is on the menu?
Lan: First, what a tool schema is, and why an agent needs one.
Minh: Then the reactor tool, and three calls to it.
Lan: Then the one mistake the validator cannot see.
Minh: And at the end, how to test the tools without any model.

## Tool schemas {cafe}
[still]
Minh: Lan, what is a tool schema?
Lan: When a model calls a tool, it fills in a form: the arguments.
Lan: The schema describes that form. Which fields, which types, which limits.
Minh: Like "volume is a number, greater than zero".
Lan: Exactly. It is written in JSON Schema, a public standard.
Minh: And the model reads it?
Lan: The model reads the names and the descriptions. That is all it sees of the tool.
Lan: Then a validator checks every call against the schema, before the tool runs.
Minh: So a bad call is stopped at the door.
Lan: Some bad calls. That is the point of today's post.

## The work {desk}
Minh: The work behind the post is two merged pull requests in process-sim-lab.
Lan: That is a small process simulation library.
Lan: In November it got an agent layer.
Lan: The first pull request added one JSON Schema per operation. 9 tools in all.
Minh: Every property has its SI unit, and every schema has an example input.
[code schemas.py 1-5 | schemas.py: what the module says]
Lan: Here is the top of schemas.py.
Lan: Each schema is a plain dict, so it can be handed to an agent as a tool definition.
Minh: And every property states its SI unit in its description.
Lan: The second pull request added a runner and 10 evaluation cases. We come back to those.

## The reactor tool {classroom}
[code schemas.py 243-253 hl 247-249 | schemas.py: the reactor arguments]
Minh: Which tool does the post use?
Lan: The CSTR, a continuous stirred-tank reactor with one first-order reaction.
Lan: Here are its arguments. Look at the three numbers.
Minh: The rate constant k, in one over seconds, at least zero.
Lan: The volume V, in cubic metres, greater than zero.
Minh: And the volumetric flow Q, in cubic metres per second, greater than zero.
Lan: The unit is in the description. The limit is in the schema keyword.
[code unit_slip.py 35-38 | unit_slip.py: the reactor in three lines]
Minh: The post comes with a small script. It needs only the Python standard library.
Lan: Here is the reactor model. The space time tau is V over Q.
Lan: Multiply by k, and you get the Damkohler number.
Minh: The conversion X is that number over 1 plus that number.
Lan: With k 0.01, V 2 and Q 0.004, tau is 500 seconds.
Minh: And X is 0.8333.

## Three calls {desk}
[code unit_slip.py 41-45 | unit_slip.py: three calls to the tool]
Lan: The script makes three calls to the tool.
Minh: The first has the right units: Q is 0.004 cubic metres per second.
Lan: The second has a volume of -2.
Minh: And the third types the flow as 4. Someone meant litres per second.
[code unit_slip.py 28-31 | unit_slip.py: the range checks]
Lan: This check is a small stand-in for the library's validator.
Lan: It has the same error format.
Lan: A minimum, and an exclusive minimum. A path to the field, then the message.
[output unit_slip.expected 1-3 hl 2 | python unit_slip.py]
Minh: And the output?
Lan: Right units: accepted, X is 0.8333.
Minh: Negative volume: rejected. The message names the field, dollar dot volume.
Lan: So the model can fix exactly that field and try again.
[output unit_slip.expected 1-3 hl 3 | python unit_slip.py]
Minh: And the flow typed as 4?
Lan: Accepted. X is 0.0050.
Minh: That is the trap. 4 is a valid positive number.
Lan: Right. The schema cannot know that it meant 0.004 cubic metres per second.

## The silent error {classroom}
[chart Conversion X of the same reactor | max 1 | Q in m3/s = 0.8333 (0.8333) | Q typed in L/s = 0.0050 (0.0050) | note Toy CSTR call, k = 0.01 1/s, V = 2 m3 | source unit_slip.expected]
Minh: Here it is as a chart.
Lan: The same reactor, the same call, one number in the wrong unit.
Minh: The conversion drops from 0.83 to 0.005.
Lan: The answer is wrong by more than 100 times.
Minh: And nothing fails. No error, no warning.
Lan: An agent would report that number with full confidence.
Minh: So a passing validator is not a correct call.
Lan: Exactly. A schema checks type and range. It cannot check meaning.

## The unit in the description {cafe}
[code schemas.py 247-249 hl 249 | schemas.py: the unit is in the description]
Minh: So what is the fix?
Lan: Every property description states its SI unit.
Lan: Here: volumetric flow Q, m3 per second, greater than zero.
Minh: Why the description, and not a field name like flow in m3 per second?
Lan: The description is the text the model reads for each field.
Lan: The post says it plainly: that text is all the model ever sees of the unit.
[points Where the unit lives | The schema keyword: type and range | The description: the unit, in words | The example input: one call with the right units]
Minh: And the example input helps too.
Lan: Yes. The example call shows a flow of 0.004, not 4.
Minh: So a model that copies the example's scale gets it right.
Lan: That is the idea. But the post is careful here.

## The runner and the cases {desk}
[code runner.py 9-19 hl 9-17 | runner.py: plain JSON or a typed error]
Minh: What did the second pull request add?
Lan: A runner. It validates a call, runs the operation, and returns plain JSON.
Minh: And when the call is bad?
Lan: A typed error, never an exception.
Lan: Unknown tool, invalid input, model error, or convergence error.
Minh: Invalid input lists each problem with its path, like dollar dot volume.
Lan: So the model gets something it can act on.
[code 01-cstr-first-order.json 1-16 hl 4 | evals/cases/01-cstr-first-order.json]
Minh: And the evaluation cases?
Lan: 10 fixed tool calls. Here is the first one, the same reactor as the post.
Lan: Each case names the hand-checked test it came from, and its tolerance.
Minh: So the expected answer is not made up for the case.
Lan: Right. It comes from a unit test with a hand check.
[code evaluate.py 20-23 | evaluate.py: no LLM is called]
Minh: And the result?
Lan: 10 out of 10 pass, with no LLM call at all.
Minh: Why does that matter?
Lan: If a model later gets a wrong answer, the tool is not the first suspect.

## The limits {cafe}
[points The limits | A toy example: one tool, three calls | The unit in words helps only if the model reads it | Not tested yet: whether a model reads the units | The cases test the tools, not the agent | source post.md]
Minh: Is the problem solved, then?
Lan: No. It is a toy example, one tool and three calls.
Lan: And the post says what is not tested yet.
Minh: Whether a model actually reads the units.
Lan: Right. The description helps only if the model uses it.
Minh: And the 10 cases test the tools, not the agent.
Lan: Yes. They are the floor, not the ceiling.
[points The lesson | A schema checks type and range | Write the unit into every description | Test the tools without the model first]
Minh: So the lesson of the post?
Lan: A schema checks type and range.
Minh: Write the unit into the description.
Lan: And test the tools without the model first.

## Recap {classroom}
[card Recap | A tool schema tells the model what to fill in | The validator rejects volume -2 and names the field | Flow typed as 4 L/s passes: X drops from 0.8333 to 0.0050 | The unit goes in every description | 10 evaluation cases pass with no LLM call]
Lan: Let's recap.
Minh: A tool schema tells the model what to fill in, and a validator checks it.
Lan: The validator rejected a volume of -2, and named the field.
Minh: But a flow typed in litres per second passed.
Lan: The conversion fell from 0.8333 to 0.0050, with no error.
Minh: So every description states its SI unit.
Lan: And 10 evaluation cases test the tools, with no model at all.
Minh: The script is next to the post. Run it, and try another flow.
Lan: And tell us: how do you tell an agent which units a tool expects?
Lan: Thanks for watching Lab to Prod. See you next time.
Minh: Bye for now.
