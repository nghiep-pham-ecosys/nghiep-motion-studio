<!-- Talk file of the narrated explainer for llm-cost.md (next to this file): ledger entry cfe-cost-basics. -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/explainer-2026-12-22/llm-cost.md --talk samples/explainer-2026-12-22/llm-cost.talk.md -->
<!-- Thumbnail: "Same question" / "100x the price" -->
Title: LLM API Cost: What One Call Really Costs You
Job: en-2026-12-22-llm-cost-explainer
Lang: en
Narrator: Nghiep | @host
Hook: LLM API cost is easy to misread. In one example from the Claude docs the bill says 348 output tokens, and only 36 of
  them are not thinking. I price that call, then a chat of 10 turns, with code you can run.
Bullets:
- The same cap on five models, from a twentieth of a cent to 5 cents
- Why you pay for text that you never see
- The most a call can cost, worked out before you send it
- What happens when max_tokens is too small: an empty answer with a price
- A chat of 10 turns, where the input costs more than the output
SummaryVI: Một lời gọi API LLM tốn bao nhiêu? Trong ví dụ của tài liệu Claude, hóa đơn ghi 348 token đầu ra nhưng 312 token
  là phần suy nghĩ. Video tính trần chi phí trước khi gọi, đọc hóa đơn sau khi gọi, rồi tính một cuộc chat 10 lượt: đầu
  vào phình từ 100 lên 3.700 token và tốn hơn cả đầu ra.
Links:
- The merged work: https://github.com/nghiep-pham-ecosys/claude-for-everyone-vi/commit/8a8d310d81c0a7f59234fde336c777d00f9ac925
- The course module in English: https://github.com/nghiep-pham-ecosys/claude-for-everyone-vi/tree/main/en/modules/06-cost
Sources:
- Claude pricing: https://platform.claude.com/docs/en/about-claude/pricing
- Thinking, cost control and pricing: https://platform.claude.com/docs/en/build-with-claude/thinking-steering-and-cost

## Same question, two prices
Short: The same question can cost 100 times more | With the same cap, one model costs up to 5 cents and another a twentieth of a cent. | Cùng một giới hạn token, model này tốn tới 5 cent, model kia chỉ một phần hai mươi cent.
[chart The most that 1024 output tokens can cost, in cents | Fable 5.1 = 5.12 (5.12) | Haiku 5.5 = 0.0512 (0.05)]
Host: How much does one call to a language model cost?
Host: Take the same question, and the same limit on the answer.
Host: On one model, the answer costs up to 5 cents.
Host: On another one, up to a twentieth of a cent. That is 100 times less.
Host: And most of what you pay for can be text that you never see.
[points What we work out | What the bill counts | The part of the answer that is hidden | The most a call can cost, before you send it | Why a chat gets expensive]
Host: So we read one bill, line by line.
Host: Then we put a ceiling on a call before we send it.
Host: And then we let a chat run for 10 turns, and watch the input.
Host: Part of the code comes from a course module that I merged in November.

## What the bill counts
[flow One call | tokens in, tokens out -> times the price -> your bill]
Host: You pay for tokens. A token is a piece of a word.
Host: There are two kinds: the tokens you send, and the tokens you get.
Host: Each kind has its own price, for one million tokens.
[output cost_estimate.expected 1-7 | Prices and caps, from the course script]
Host: This is the output of a script from the course.
Host: The first two columns are dollars for one million tokens.
Host: They are from the pricing page, read on 17 December.
Host: Look at Opus 5.5: 4 dollars in, and 20 dollars out.
Host: On all 5 models, output costs 5 times as much as input.
Host: So a long answer hurts more than a long question.
Host: For now. Keep that sentence in mind, because it breaks later.
Host: The last column is the interesting one. We come back to it.

## The part you never see
Short: You pay for text that you never see | In this example, 312 of 348 output tokens are hidden thinking, and all 348 are on the bill. | Trong ví dụ này, 312 trên 348 token đầu ra là phần suy nghĩ ẩn, và vẫn tính tiền.
[chart One answer, in tokens | Output on the bill = 348 (348) | Thinking = 312 (312) | Everything else = 36 (36) | source the usage example in the Claude docs]
Host: Here is an example from the Claude docs.
Host: The bill says: 348 output tokens.
Host: But 312 of them are thinking.
Host: The model thinks before it answers, and you may not see that text.
Host: What is left is 36 tokens. That is the answer, more or less.
Host: So about 90 percent of this output was thinking.
[code one_call.py 18-24 hl 19-19,21-21 | one_call.py: one call]
Host: Let's put a price on it, with Opus 5.5.
Host: The question is 25 tokens. The output is 348.
Host: The thinking tokens are a detail inside the output.
Host: They are not a third line on the bill.
[output one_call.expected 1-3 | one_call.py: the output]
Host: The call costs about 0.7 cents. Nearly all of that is output.
Host: And the last line shows a mistake that is easy to make.
Host: If you add the thinking again, you get almost double.
Host: The number looks fine. It is just wrong.
Host: So read the field names twice before you write a cost report.

## The ceiling, before you send
[flow Before the call | max_tokens -> times the output price -> the most the output can cost]
Host: That was the bill after the call. Can you know it before?
Host: Not exactly. You don't know how long the answer will be.
Host: But you can know the worst case.
Host: Every request has a setting called max tokens.
Host: It is a hard cap on the output: the thinking and the answer together.
Host: The model never writes past it.
[code cost_estimate.py 24-27 | Course script: the cap on the output cost]
Host: So the worst case is one multiplication.
Host: The cap, times the output price, divided by one million.
Host: The names are Vietnamese, because the course started in Vietnamese.
Host: "Gia" means price. The long name means: cap on the output cost.
Host: The price is not typed into the code. It comes from a config file.
Host: Prices change. With one file, you change them in one place.
Host: And if a model has no price in that file, the result is "not a number".
Host: The script does not guess. A missing price should look like a hole.
[output cost_estimate.expected 1-7 | The last column: the cap]
Host: Now read the last column again, for 1024 tokens.
Host: Opus 5.5: about 2 cents. Sonnet 5.5: about 1 cent.
Host: And Haiku 5.5: a twentieth of a cent.
Host: You know this before you send anything.

## When the ceiling is too low
Short: An empty answer that still costs money | A very small max_tokens can be used up by thinking: no answer, and a price. | Đặt max_tokens quá nhỏ: phần suy nghĩ dùng hết, câu trả lời rỗng, vẫn mất tiền.
[code tight_cap.py 11-17 | tight_cap.py: one question, two caps]
Host: So let's make the cap very small, and save money. Right?
Host: The script on screen tries it on the mock client of the course.
Host: A mock is a stand-in for the API. It costs nothing.
Host: The token counts are invented, but it follows the same rule.
Host: The same question, once with 1024 tokens, and once with 10.
[output tight_cap.expected 1-4 hl 3-4 | tight_cap.py: the output, from the mock]
Host: With the large cap, there is an answer.
Host: With 10 tokens, the thinking uses all 10.
Host: The answer is empty. And look at the end of the line.
Host: There is still a price.
Host: The stop reason tells you what happened: max tokens.
Host: So a cap is a safety belt. It is not a way to save money.

## The setting that does save money
[output cost_estimate.expected 13-15 hl 14-15 | Course script: low and high effort, from the mock]
Host: To spend less, ask for less thinking. That setting is called effort.
Host: This is the last part of the course script, again with the mock.
Host: It asks one question twice: with low effort, and with high effort.
Host: The input is the same: 28 tokens.
Host: The output grows from 14 to 24 tokens, and all of that is thinking.
Host: With a real model, the numbers will be different.
Host: But you would read them in the same way.
[code cost_estimate.py 44-52 hl 45-45,49-49 | Course script: split the bill]
Host: And this is how the script splits the bill.
Host: Input times its price. Output times its price.
Host: The thinking is listed too, but only so that you can see it.
Host: It is not in the total a second time.
Host: A test in the module checks that the total is right.
[points Two settings, two jobs | max_tokens: a hard cap, for safety | effort: a soft signal, for the bill | source the Claude docs on thinking and cost]
Host: So there are two settings, and they have two jobs.
Host: The cap is hard. It protects you from the worst case.
Host: Effort is soft. It moves the average, and it promises no number.

## Ten turns later
Short: Why a long chat gets expensive | Each turn sends the whole history again, so turn 10 sends 3,700 tokens for a question of 100. | Mỗi lượt gửi lại cả lịch sử, nên lượt 10 gửi 3.700 token cho câu hỏi chỉ 100 token.
[flow Every turn sends everything | turn 1: the question -> turn 2: the history and a question -> turn 3: a longer history and a question]
Host: One call is cheap. So where do the big bills come from?
Host: From many calls. And from one habit of chat.
Host: By default, the API has no memory of your last call.
Host: So in the simple setup, every turn sends the whole history again.
[code one_call.py 26-33 hl 29-31 | one_call.py: an example chat]
Host: Here is an example, with made-up sizes.
Host: A question is 100 tokens, and an answer is 300.
Host: There is no thinking here, and no cache. We run 10 turns.
[chart Input tokens in one turn (example) | Turn 1 = 100 (100) | Turn 10 = 3700 (3,700) | source one_call.py]
Host: Turn 1 sends 100 tokens.
Host: Turn 10 sends 3,700. The new question is still only 100.
[output one_call.expected 4-7 hl 6-6 | one_call.py: the output]
Host: In all, the chat sends 19,000 tokens, and gets 3,000 back.
Host: And here the rule from the start breaks.
Host: An output token costs 5 times more, but the input costs more in total.
Host: The whole chat is about 7 cents on Sonnet 5.5.
Host: With 1,000 chats like this, every day, you pay 68 dollars a day.
Host: The sizes are invented, so don't copy the 68 dollars.
Host: Copy the script, and put in your own numbers.
Host: Prompt caching attacks exactly this part. I made another video about it.

## What I take from this
Short: A cost estimate is for blocking | Work out the worst case before the call, and refuse it when it is over budget. | Ước tính trước khi gọi là để chặn, không phải để báo cáo.
[points My view | Before the call: a ceiling, to block | After the call: the usage numbers, to learn | Never judge a price by one call | source my course module 06]
Host: Here is my view.
Host: An estimate before the call is for blocking, not for reporting.
Host: If the worst case is over the budget, don't send it.
Host: After the call, read the real numbers, and learn from them.
Host: And never judge the cost by one call.
Host: Multiply it by the turns, by the users, and by the retries.
[points The limits | The cap covers the output, not the input | The cap holds for one request, not for a whole loop | 100 times the price is not 100 times the bill | source llm-cost.md]
Host: There are limits. This ceiling covers only the output.
Host: The input comes on top. The API can count it for you first.
Host: And it holds for one request. An agent that loops needs its own budget.
Host: Watch the fine print too. Haiku 5.5 has a second price list.
Host: Over 100,000 tokens in the prompt, every token costs 5 times more.
Host: This example never gets near that. A chat with a big document can.
Host: One more: the cheap model was 100 times cheaper per token.
Host: That does not make your bill 100 times smaller.
Host: Models do not think the same amount, and some need a second try.
Host: So measure both on your own task.

## Check yourself
[points One question | The bill says 348 output tokens | It also says 312 thinking tokens | How many output tokens do you pay for?]
Host: A quick check. The bill says 348 output tokens, and 312 thinking tokens.
Host: How many output tokens do you pay for?
Host: It is 348. The thinking is already inside.
[points One more | The cap is 1024 tokens | The output price is 10 dollars per million | What is the most that the output can cost?]
Host: One more. The cap is 1024 tokens, and the output price is 10 dollars.
Host: What is the most that the output can cost?
Host: About 1 cent. You can do it in your head: a thousandth of 10 dollars.
Host: The code, the prices and the fact check are linked below.
Host: The voice is my own, cloned by a local AI model.
Host: And your turn: what does one call cost in your project?
