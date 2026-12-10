<!-- Talk file of the narrated explainer for the lab-to-prod post 2026-12-11-ai-eng-p7 (the copy next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/explainer-2026-12-11/2026-12-11-ai-eng-p7 --talk samples/explainer-2026-12-11/ai-eng-p7.talk.md -->
Title: Lab to Prod: check an agent's cost cap before the call
Job: en-2026-12-11-ai-eng-p7-explainer
Lang: en
Narrator: Nghiep | host.png

## Intro
[image image.png | The post of the day]
Host: Hello, and welcome to Lab to Prod.
Host: Today I open one post, and the work behind it.
Host: The voice you hear is my own voice, cloned by a local AI model.
Host: The post is called: check an agent's cost cap before the call.
Host: It is part 7 of my AI Engineering notes.
Host: The card is a table, from a toy example with a cap of $0.004.
Host: Check after each call: 5 calls, $0.005224, over the cap.
Host: Check before each call: 4 calls, $0.003924, under the cap.
Host: The ceiling of one call is 1024 tokens times $0.50 per million.
Host: The headline: the cap fires too late.
[points Today | An agent loop and what each call costs | Three stop conditions | The output ceiling of one call | A toy run: check after, check before | Why it is a lower bound | The same arithmetic for a whole course]
Host: Here is the plan.
Host: First, an agent loop, and what each call costs.
Host: Then the three ways my course's loop can stop.
Host: Then the output ceiling, the number that makes the check possible.
Host: Then a toy run, checked after and checked before.
Host: Then why the check is only a lower bound.
Host: And at the end, the same arithmetic for a whole course.

## The problem
[flow An agent loop | Send the history -> The model answers -> Run the tools -> Add the results to the history]
Host: An AI agent calls the model again and again, until the job is done.
Host: Each turn sends the history, gets an answer, and runs the tools.
Host: Then the results go back into the history, and the loop goes round.
Host: Each call costs a little money.
Host: Input tokens at one price, output tokens at another.
[points The usual check | Spend the call | Add its cost to the total | Total over the cap? Stop | source post.md]
Host: The usual way to cap the spend is simple.
Host: After each call, add its cost to the total.
Host: If the total is over the cap, stop.
Host: It is tempting, because after the call you know the exact cost.
Host: But think about when that check fires.
Host: By the time it fires, the call that broke the cap is already paid for.
Host: The check is right about the total. It is just too late.

## Three stop conditions
[points The course's agent loop | A course module on agents and workflows | Runs in mock mode with no API call | Three stop conditions | source work.yaml (cfe-agents-workflows) and post.md]
Host: I built this check into my Claude course, which is in Vietnamese.
Host: The agents module has an agent loop, written by hand.
Host: It runs in mock mode, with no API call.
Host: The module also has an approval step for tools with side effects.
Host: And it writes a JSON trace.
[points Three stop conditions | The model's stop_reason | A turn limit | A cost cap, checked before each call | source post.md]
Host: The loop has three stop conditions.
Host: First, the model's stop reason. When the model is done, the loop ends.
Host: Second, a turn limit. It stops a loop that never finishes.
Host: Third, a cost cap.
Host: And the cost cap is checked before each call, not after.
Host: But how can you check a cost before the call has happened?

## The ceiling
[points The output ceiling | max_tokens caps the output of one call | ceiling = max_tokens x output price | Known before the call | source post.md]
Host: The answer is max tokens.
Host: Every call to the model sets max tokens.
Host: It is the most output the model may write in that call.
Host: So the output of the next call has a ceiling in money.
Host: Max tokens times the output price.
Host: And that number is known before the call is sent.
[points Claude Haiku 5.5 list prices | Input: $0.10 per million tokens | Output: $0.50 per million tokens | For prompts up to 100,000 tokens | Above that: $0.50 and $2.50 | source cost_cap.py and the Claude pricing page]
Host: The course uses Claude Haiku 5.5.
Host: Its list price is $0.10 per million input tokens.
Host: And $0.50 per million output tokens.
Host: Those prices are for prompts up to 100,000 tokens.
Host: Above that, they rise to $0.50 and $2.50.
Host: The toy run stays far below that line.
[code cost_cap.py 15-17 | cost_cap.py: prices, max_tokens and the cap]
Host: Here are the numbers in code.
Host: The prices, per token.
Host: Max tokens is 1024, as in the course's own cost estimate.
Host: The cap is $0.004 for one agent run.
Host: That is very small on purpose, so the toy run hits it.
Host: And the ceiling is max tokens times the output price.
[output cost_cap.expected 1-3 hl 1 | python cost_cap.py]
Host: The first line of the output prints it.
Host: 1024 times $0.50 per million is $0.000512.
Host: About half a thousandth of a dollar, for the longest answer one call can give.

## The toy run
[code cost_cap.py 19-20 | cost_cap.py: the toy turns]
Host: Now the toy run.
Host: The token counts are made up. No API is called.
Host: Each pair is one turn: the input tokens, then the output tokens.
Host: The input grows, from 3000 to 10500, because the history is sent again.
Host: The output stays at or under 1024, the max tokens.
[code cost_cap.py 23-31 hl 28-30 | cost_cap.py: the check after]
Host: Here is the loop, with both checks in it.
Host: The check after is the usual one.
Host: Spend the call, add its cost, then compare the total with the cap.
Host: If it is over, return the number of calls and what was spent.
[code cost_cap.py 23-31 hl 26-27 | cost_cap.py: the check before]
Host: The check before comes first in the loop.
Host: Before the call, take what was spent so far.
Host: Add the ceiling of the next call.
Host: If that sum passes the cap, stop, and do not make the call.
Host: Two lines of code. The only change is where the check sits.
[output cost_cap.expected 1-3 hl 2 | python cost_cap.py]
Host: Here is the check after.
Host: It made 5 calls, and spent $0.005224.
Host: After call 4, the total was still under the cap.
Host: So call 5 went ahead, and the total jumped over.
Host: The check fired, but only after the money was gone.
[output cost_cap.expected 1-3 hl 3 | python cost_cap.py]
Host: And here is the check before.
Host: It made 4 calls, and spent $0.003924.
Host: Before call 5, it added the ceiling to the total.
Host: That sum passed the cap, so call 5 never happened.
Host: It stopped just under $0.004.
[chart Calls made in the toy run | max 5 | Check after: over = 5 (5) | Check before: under = 4 (4) | note Toy example with made-up token counts and a $0.004 cap | source cost_cap.expected]
Host: Same loop, same turns, same cap.
Host: The check after made one call too many.
Host: The check before made one call fewer, and stayed under.
Host: In a real agent, that one call can be the biggest one of the run.
Host: Because the input grows every turn.

## A lower bound
[points Only a lower bound | The check counts the output ceiling | It leaves the input out | The input grows every turn | source post.md and cost_cap.py]
Host: Now the honest part.
Host: The check before is only a lower bound.
Host: It counts the output ceiling of the next call.
Host: But it leaves the input of that call out.
Host: And the input grows every turn, as the history goes back in.
Host: In the toy run, the input of the last turn is 10500 tokens.
Host: So the real cost of the next call can be higher than the check thinks.
[points How to tighten it | The request is known before the call | Count its input tokens first | Add their cost to the ceiling | source post.md]
Host: Can we do better? Yes.
Host: The request is fully known before it is sent.
Host: So you can count its input tokens first.
Host: Add their cost to the output ceiling.
Host: Then the check is tighter.
Host: The post says exactly that: counting input tokens first would tighten it.
Host: The course's loop uses the simple check.
Host: And even the simple check stopped the extra call in the toy run.

## A whole course
[points The same arithmetic, before the first real call | Every course script against the real API | Haiku 5.5 with max_tokens 1024 | Summed module by module | source work.yaml (cfe-course-cost-estimate)]
Host: The same arithmetic works before the first real call.
Host: My course has many scripts, and the lessons run them in mock mode.
Host: But a student may want to run every script against the real API.
Host: How much could that cost, at most?
Host: Each module has a worst-case figure, for its input and output.
Host: Then sum them, module by module.
[code cost_cap.py 40-44 | cost_cap.py: the course's worst case]
Host: Here are the module sums, copied into the toy script.
Host: Most modules cost a few thousandths of a dollar.
Host: Module 08, the agents module, is the big one.
[output cost_cap.expected 4 | python cost_cap.py]
Host: The worst case for the whole course is about $0.072.
Host: The agents module is $0.041 of it, 57 percent.
Host: That makes sense. Agents make many calls.
[points What this number is | An estimate from list prices | Not a measured bill | The module itself runs in mock mode | source post.md and work.yaml]
Host: But be clear about what this number is.
Host: It is an estimate from list prices, not a measured bill.
Host: It was not measured with real calls.
Host: And it is a worst case, not a typical run.
Host: It is still useful. A student knows the worst case before the first call.

## The lesson
[points The lesson | max_tokens turns cost into a number you know | Check the cap before the call | It is a lower bound: the input is left out | Count input tokens to tighten it]
Host: So what is the lesson?
Host: Max tokens turns cost into a number you know before the call.
Host: So that is where to check the cap: before the call, not after.
Host: A check after the call is right about the total, and always late.
Host: The check before is cheap: two lines in the loop.
Host: It is a lower bound, because it leaves the input out.
Host: Counting input tokens first would tighten it.

## Recap
[points Recap | Checked after: the call that broke the cap is paid for | Ceiling = max_tokens x output price | Toy run: after 5 calls over, before 4 calls under | A lower bound: the input is left out | Whole course: at most about $0.072, an estimate]
Host: Let's recap.
Host: Checked after each call, the call that broke the cap is already paid for.
Host: The output ceiling of a call is max tokens times the output price.
Host: In the toy run, the check after made 5 calls and went over.
Host: The check before made 4 calls and stayed under.
Host: It is a lower bound, because the input is left out.
Host: And for the whole course, the worst case is about $0.072, an estimate.
Host: Tell me: how do you cap what one agent run can spend?
Host: Thanks for watching Lab to Prod. See you next time.
