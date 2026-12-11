<!-- Talk file of the narrated explainer for the lab-to-prod post 2026-12-14-ai-eng-p8 (the copy next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/explainer-2026-12-13/2026-12-14-ai-eng-p8 --talk samples/explainer-2026-12-13/ai-eng-p8.talk.md -->
Title: Lab to Prod: a tool said ok: true with NaN inside
Job: en-2026-12-13-ai-eng-p8-explainer
Lang: en
Narrator: Nghiep | @host

## Intro
[image image.png | The post of the day]
Host: Hello, and welcome to Lab to Prod.
Host: Today I open one post, and the work behind it.
Host: The voice you hear is my own voice, cloned by a local AI model.
Host: The post is called: ok true, with NaN inside.
Host: It is part 8 of my AI Engineering notes.
Host: The card is a table, from a toy example.
Host: Three inputs, and each one passes the schema.
Host: Tau, the space time, comes out as infinity.
Host: The Damköhler number is zero times infinity. That is NaN, not a number.
Host: And the old runner still answered ok: true.
Host: The headline: no exception, still wrong.
[points Today | What a tool runner does | The input that broke it | Why no exception was raised | Why JSON cannot carry NaN | The fix, in two parts | What is not tested yet]
Host: Here is the plan.
Host: First, what a tool runner does.
Host: Then the input that broke it.
Host: Then why nothing raised an exception.
Host: Then why JSON cannot carry NaN or infinity.
Host: Then the fix, which has two parts.
Host: And at the end, what I have not tested yet.

## The runner
[points The tool runner | Sits between a model and process-sim-lab | Validates each call | Runs it | Returns ok: true with the result, or a typed error | source post.md]
Host: process-sim-lab is my process simulation library.
Host: An AI model can call its operations as tools.
Host: Between the model and the library sits a tool runner.
Host: It validates each call against a schema.
Host: Then it runs the operation.
Host: And it returns ok: true with the result, or a typed error.
Host: A typed error tells the model what went wrong, and where.
Host: So the model can read it and try again.
[points The rule it followed | No exception: ok: true | An exception: a typed error | source post.md]
Host: The rule sounds safe.
Host: If the tool raised no exception, the answer is ok: true.
Host: If it raised one, the answer is a typed error.
Host: But a tool can finish without an exception, and still be wrong.
Host: This post is about one such case.

## The input that broke it
[points The test input | A stirred tank, first order | k = 0 1/s | V = 1e308 m3 | Q = 1e-300 m3/s | Each value passes the schema | source post.md]
Host: Here is the input that broke it. It is now a test.
Host: A stirred tank reactor, with a first-order reaction.
Host: The rate constant k is zero.
Host: The volume is ten to the power three hundred and eight cubic metres.
Host: The flow is ten to the power minus three hundred cubic metres per second.
Host: Silly numbers. But each one passes the schema.
[points What the schema asks | k at least 0 | V greater than 0 | Q greater than 0 | source nan_result.py]
Host: The schema asks for k at least zero.
Host: And for a volume and a flow greater than zero.
Host: Zero is allowed for k. A huge volume and a tiny flow are positive.
Host: So the call is valid, and the runner lets it through.
[code nan_result.py 18-21 | nan_result.py: the toy reactor]
Host: The toy script copies the arithmetic of the reactor.
Host: The space time tau is the volume over the flow.
Host: The Damköhler number is k times tau.
Host: And the conversion is Da over one plus Da.
Host: Three lines. Nothing here can raise for these inputs.
[output nan_result.expected 1 | python nan_result.py]
Host: Here is what the script prints.
Host: The space time is inf, infinity.
Host: The volume is already near the largest float.
Host: Divide it by a tiny flow, and the result overflows to infinity.
Host: Then k times tau is zero times infinity.
Host: That has no value, so Python gives NaN.
Host: And the conversion is NaN too.

## No exception anywhere
[points No exception anywhere | V / Q overflows: inf, no error | 0 * inf: NaN, no error | NaN / (1 + NaN): NaN, no error | So the old runner said ok: true | source post.md]
Host: Now look at what did not happen.
Host: The division overflowed, and Python raised nothing.
Host: Zero times infinity gave NaN, and Python raised nothing.
Host: The tool finished normally, and returned three numbers.
Host: So the old runner followed its rule, and answered ok: true.
Host: The model would read ok: true, and trust the result.
Host: No crash does not mean a correct answer.
[points Why the schema could not catch it | The schema checks each value on its own | k, V and Q are each fine | The trouble is in V / Q, a combination | Only the result shows it | source post.md and nan_result.py]
Host: Why did the schema not catch this?
Host: A schema checks each value on its own.
Host: Is k a number? Is it at least zero? Yes.
Host: Is the volume positive? Yes. Is the flow positive? Yes.
Host: The trouble is not in any one value.
Host: It is in the combination: a huge volume over a tiny flow.
Host: You could try to write a rule for every such combination.
Host: But there are many operations, and many ways to combine inputs.
Host: The result is the one place where every problem shows up.
Host: So that is where the runner should look.

## JSON and NaN
[output nan_result.expected 2 | python nan_result.py]
Host: There is a second problem.
Host: The runner sends its reply as JSON.
Host: Python's json dumps writes NaN and Infinity by default.
Host: Look at the second line. Infinity and NaN, as bare words.
[points JSON does not permit them | RFC 8259: Infinity and NaN are not permitted | A strict parser can reject the whole reply | source post.md]
Host: But JSON does not permit them.
Host: RFC 8259, the JSON standard, says so.
Host: So a strict parser on the other side can reject the whole reply.
Host: Not just the bad number. Everything.
[output nan_result.expected 3 | python nan_result.py]
Host: Python can be strict too.
Host: With allow nan set to false, json dumps refuses.
Host: Out of range float values are not JSON compliant.

## The fix, part one
[points The fix in pull request 39 | Walk the result: a NaN or infinity is a model_error with its path | A huge integer is invalid_input, not an OverflowError | source post.md]
Host: The fix is in pull request 39 of process-sim-lab.
Host: It has two parts.
Host: The first part: the runner walks the result before it says ok.
Host: If it finds a NaN or an infinity, it returns a model error.
Host: And the error names the path of the first bad number.
[code nan_result.py 24-32 | nan_result.py: check(), a stand-in for the runner's new check]
Host: The toy script has a small stand-in for that check.
Host: It takes a value and a path, starting at the dollar sign, the root.
Host: A float is fine if it is finite. If not, return its path.
Host: A dictionary is walked key by key, and the path grows with each key.
Host: The first bad number wins.
[output nan_result.expected 4 | python nan_result.py]
Host: On the toy result, the check points at the space time.
Host: That is the first number that is not finite.
Host: The real runner does the same, and calls the result a model error.
Host: The inputs were valid, but the reactor model cannot compute them.
[points What the model sees now | Before: ok: true, and NaN inside the result | After: ok: false, type model_error | The message names the path of the bad number | The reply is valid JSON again | source post.md and work.yaml]
Host: Compare the two replies the model gets.
Host: Before the fix: ok true, with NaN and infinity inside the result.
Host: The model has no reason to doubt it.
Host: After the fix: ok false, and the error type is model error.
Host: The message says where the result stopped being finite.
Host: And it says the inputs are outside what the reactor model can compute.
Host: There is no NaN left in the reply, so it is valid JSON again.
Host: An AI model reading that can change its inputs, or tell the user why.

## The fix, part two
[code nan_result.py 43-46 | nan_result.py: an integer too long for a float]
Host: The second part is about integers.
Host: A model could send a volume as an integer with 400 digits.
Host: That is too long for a float.
Host: Checking that it is finite needs a float, so the check itself crashes.
[output nan_result.expected 5 | python nan_result.py]
Host: Python raises OverflowError: int too large to convert to float.
Host: In the runner, that error crashed the validator.
Host: Now it is invalid input, at the path of the volume.
Host: The model gets a field name, not a crash.
[points The merged work | process-sim-lab pull request 39, merged 2026-12-04 | An integer too large for a float: an input issue with its path | A NaN or infinity in a result: a model error, not ok | source work.yaml (psl-runner-overflow)]
Host: This is the merged work behind the post.
Host: Pull request 39, merged on the fourth of December.
Host: An integer too large for a float is an input issue, with its path.
Host: And a NaN or infinity anywhere in a result is a model error, not ok.

## Limits and a correction
[points What I have not tested | How a model reacts to these errors | The check proves the reply is valid JSON | Not that the model uses the error well | source post.md]
Host: Now the honest part.
Host: I have not tested how a model reacts to these errors.
Host: The fix makes the reply valid, and it names the bad field.
Host: Whether a model then fixes its call is a separate question.
Host: That needs a test with a real model, and I have not run one.
[points A correction to part 5 | When it went out, the runner had 10 tools | Not 9 | source post.md]
Host: And one correction to part 5 of these notes.
Host: When that post went out, the runner had 10 tools, not 9.
Host: Same runner, so the correction lives here, in one line.

## The lesson
[points The lesson | No exception is not the same as correct | Check that every number in the result is finite | Return an error with the path of the bad number | Keep the reply valid JSON]
Host: So what is the lesson?
Host: No exception is not the same as a correct answer.
Host: Before you return ok: true, check that every number in the result is finite.
Host: If one is not, return an error with the path of that number.
Host: And keep the reply valid JSON, so a strict parser accepts it.

## Recap
[points Recap | Three valid inputs: k = 0, V = 1e308, Q = 1e-300 | tau overflows to inf; 0 * inf = NaN | The old runner said ok: true | Now: model_error with the path | A 400-digit integer: invalid_input at $.volume]
Host: Let's recap.
Host: Three inputs passed the schema, and the arithmetic overflowed.
Host: Tau became infinity, and zero times infinity became NaN.
Host: The old runner saw no exception, and said ok: true.
Host: Now it returns a model error, with the path of the first bad number.
Host: And a 400-digit integer is invalid input, not a crash.
Host: Tell me: how do your tools report a result that finished, but is nonsense?
Host: Thanks for watching Lab to Prod. See you next time.
