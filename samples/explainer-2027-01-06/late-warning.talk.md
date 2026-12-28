<!-- Talk file of the narrated explainer for late-warning.md (next to this file): ledger entries ecosys-context-watch and ecosys-context-watch-400k. -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/explainer-2027-01-06/late-warning.md --talk samples/explainer-2027-01-06/late-warning.talk.md -->
<!-- Thumbnail: "Limit: 400k" / "Warned at 577k" -->
Title: Claude Code Context Window: A Warning 177k Tokens Late
Job: en-2027-01-06-late-warning-explainer
Lang: en
Narrator: Nghiep | @host
Hook: My Claude Code hook should warn me when the context reaches 400,000 tokens. In a test with made-up sessions, it spoke at
  577,000. The number was right to the last token. The hook just looks at the wrong moment.
Bullets:
- Why a hook on your prompt misses what happens inside a long task
- The three usage fields that make up the context, and why one of them says 3
- Why this needs a large auto-compact window, and what the default does
- What a big context costs, with no limit, at 400,000 and at 150,000
- Two better places for the check, PostToolBatch and the status line
SummaryVI: Hook Claude Code của tôi phải cảnh báo khi ngữ cảnh chạm 400.000 token. Trong bài thử với các phiên giả định, nó lên
  tiếng ở mức 577.000. Con số cộng đúng, chỉ là hook kiểm tra sai thời điểm. Video chỉ ra cách đọc ba trường usage, tính chi phí khi
  có và không có giới hạn, rồi so sánh hai chỗ đặt kiểm tra tốt hơn là PostToolBatch và thanh trạng thái. Với cài đặt mặc định, Claude Code
  tự nén ngữ cảnh trước mức 400.000, nên bài này dành cho phiên đã mở rộng cửa sổ auto-compact.
Links:
- The merged hook: https://github.com/nghiep-pham-ecosys/ecosys/pull/185
- The new limit: https://github.com/nghiep-pham-ecosys/ecosys/pull/191
Sources:
- Claude Code hooks: https://code.claude.com/docs/en/hooks
- Claude Code status line: https://code.claude.com/docs/en/statusline
- Claude Code, the auto-compact window: https://code.claude.com/docs/en/model-config
- Claude Code and prompt caching: https://code.claude.com/docs/en/prompt-caching
- Prompt caching, the usage fields: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- Context windows: https://platform.claude.com/docs/en/build-with-claude/context-windows
- Claude pricing: https://platform.claude.com/docs/en/about-claude/pricing

## A smoke alarm on a timer
Short: In a test, my warning came 177,000 tokens late | The hook adds up the right number, but it only looks when you send a prompt. | Hook cộng đúng con số, nhưng chỉ nhìn vào lúc bạn gửi prompt.
[chart Context when the warning comes, in tokens | The limit = 400000 (400k) | Short questions = 402000 (402k) | A long task, latest = 577000 (577k) | source late_warning.expected]
Host: I have a small alarm in Claude Code.
Host: At 400,000 tokens of context, it should tell me.
Host: In a test with made-up sessions, it spoke at 577,000.
Host: The number was right, to the last token.
Host: The alarm just wasn't looking. It looks when I send a prompt.
Host: And between two prompts, an agent can work for a long time.
Host: So the repair is not a better number. It's a better moment.
[flow Where the alarm looks | your prompt: check -> call, call, call, call: no check -> your next prompt: check]
Host: Think of a smoke alarm that wakes up once an hour.
Host: It measures the smoke perfectly. But the fire doesn't wait.

## Three tokens, says the record
[points What is in the context? | The rules and the tools | Your messages and the answers | Every file it read, every test output | All of it goes in again, with every call | source late-warning.md]
Host: First, what does it measure?
Host: The context is everything that the model reads for one call.
Host: The rules, the tools, and your messages.
Host: And every file and every test output from the last hours.
Host: With each new call, all of that goes in again.
Host: So a big context is slow poison. One call is fine. Hundreds are not.
[points One reply, as an example | input_tokens: 3 | Written to the cache: 0 | Read from the cache: 212000 | The context: 212003 | source late-warning.md]
Host: How big is it? Each reply comes with a usage record.
Host: And there's a trap. The field called input tokens can say 3.
Host: Not 3,000. Just 3.
Host: With prompt caching, this field only counts the last little piece.
Host: Everything before that is in two other fields.
Host: What was written to the cache, and what was read from it.
Host: Add all three, and you get 212,003.
[code hook_excerpt.py 4-10 hl 8-8 | context-watch.py: the sum, in pull request 185]
Host: That's what my hook does. It's one line, this sum.
Host: It takes the last reply of the main session, and adds three fields.
Host: That part is today's post on my blog. And it works.
[code hook_excerpt.py 13-19 hl 14-15 | context-watch.py: speak once, then stay quiet]
Host: Then it speaks up once, and again after 50,000 more.
Host: It never blocks anything. It only says: this is getting big.

## One prompt, sixty calls
Short: One prompt can hide 60 model calls | A hook on UserPromptSubmit runs once, however long the task takes. | Hook gắn vào UserPromptSubmit chỉ chạy một lần, dù tác vụ dài bao nhiêu.
[flow What one prompt can start | "fix this test" -> read a file, run the test -> edit, run it again -> 60 calls later: done]
Host: So where does the time go wrong?
Host: You type one sentence. Fix this test, please.
Host: The agent reads a file. It runs the test. It edits, and runs it again.
Host: Each step is a call to the model, and each one adds something.
Host: You typed once. The model was called 60 times, maybe.
Host: Now, a hook in Claude Code is tied to an event.
Host: Mine is tied to the event with the name: user prompt submit.
Host: It runs before Claude starts to work on the prompt. Once.
Host: What comes after that, it can't see.
Host: So how late can the warning be, in the worst case? [pause 6]
[points The worst delay | One whole task | Calls per prompt x new tokens per call | 60 x 3000 = 180000 tokens | source late-warning.md]
Host: One whole task. If you cross the line on the first call,
Host: you hear about it after the last one.
Host: 60 calls, with 3,000 new tokens each. That's up to 180,000.
Host: But that's a sum on paper. So let's ask the hook itself.

## Ask the real hook
[code late_warning.py 32-37 hl 36-36 | late_warning.py: call the real hook]
Host: The test doesn't copy the hook. It runs the real one.
Host: It writes a transcript, as Claude Code would.
Host: It hands over the path, and waits. Does the hook say something, or not?
[code late_warning.py 46-54 hl 50-51, 53-54 | late_warning.py: two moments for the same check]
Host: And it does this in two ways.
Host: Once at each prompt, like today. And once after each call.
Host: There are three kinds of sessions: short questions, a normal task, and a long one.
Host: Each kind runs 20 times, with a different start.
Host: The sessions are made up. And they may grow up to one million tokens.
Host: That's a setting. By default, on a model with a window that big,
Host: Claude Code makes a summary by itself, at about 367,000 tokens.
Host: Then this alarm almost never rings. The test is for the big window.
Host: Why 20? Because luck plays a part here.
Host: If a task ends just after the limit, the late alarm looks good.
[output late_warning.expected 1-5 hl 5-5 | The hook as it is: once per prompt]
Host: Here is the hook as it is today.
Host: With short questions, it's fine. 402,000, every time.
Host: With a normal task of 15 calls, it's up to 442,000.
Host: And with a long task, anything from 401,000 to 577,000.
Host: In the worst case, all 60 calls were already at the limit or over it.
[output late_warning.expected 6-9 hl 9-9 | The same hook, after each call]
Host: And now the same file, called after each call.
Host: 402,000 at the latest. In every kind of session.
Host: Not one line of the sum has changed. Only the moment.
[points The worst of the 20, step by step | It starts at 40000 tokens | First prompt done: 217000 | Second prompt done: 397000, no warning | Third prompt done: 577000, now it speaks | source late-warning.md]
Host: Let's walk through the worst one, because it's almost funny.
Host: It starts with 40,000 tokens. You send the first prompt.
Host: 60 calls later, the last reply had 217,000. The hook looks. All good.
Host: You send the second one. After that, it's 397,000.
Host: The hook looks again. That's under 400,000. So it says nothing.
Host: And that's correct! It's only 3,000 tokens under the line.
Host: So you send the third prompt, and the very first call hits the limit.
Host: 59 more calls follow, and nobody looks.
Host: The next check comes with your fourth prompt.
Host: The check passed at 99 percent of the limit. And then it went to sleep.
Host: A check tells you about now. It doesn't tell you about the next hour.

## Is a big context so bad?
Short: 300 agent calls, 35 dollars or 18.51 | Every call reads the whole context again, so a limit cuts the bill almost in half in this example. | Mỗi lần gọi đều đọc lại toàn bộ ngữ cảnh, nên có giới hạn là giảm gần một nửa chi phí trong ví dụ này.
[points One call, only for reading | Claude Opus 5.5: $0.20 for a million cached tokens | 60000 tokens: about 1 cent | 577000 tokens: about 12 cents | source late-warning.md and the Claude pricing page]
Host: You may ask: so what? It's all in the cache, and the cache is cheap.
Host: That's true. On Opus 5.5, a million cached tokens cost 20 cents.
Host: So with 60,000 tokens, one call reads for about 1 cent.
Host: With 577,000, it's about 12.
Host: That still sounds like nothing. But an agent doesn't make one call.
[output late_warning.expected 11-14 hl 12-13 | One session with 300 calls]
Host: So here's one session with 300 calls. The sizes are made up.
Host: It starts with 60,000 tokens, and each call adds 3,000.
Host: The price of the answers is left out. It's the same in every row.
Host: With no limit at all, it costs 35 dollars.
Host: With a limit of 400,000, it's 18 and a half.
Host: At the limit, the old conversation becomes a short summary.
Host: That's called compaction. And then the context can grow again.
Host: Look at the column with the tokens. More than 152 million, for one session.
Host: It never holds more than one million at a time.
Host: But it reads the same pages again and again. That's what adds up.
Host: Now a question. What if the limit is much lower, at 150,000?
[chart Dollars for 300 calls | No limit = 35.01 ($35) | Limit 400k = 18.51 ($18.51) | Limit 150k = 15.40 ($15.40) | source late_warning.expected]
Host: You read half as many tokens. But you save only 3 dollars more.
Host: Because now there are 10 compactions, instead of 2.
Host: And each one writes a summary, and then a new cache.
Host: Writing to the cache costs 25 times as much as reading.
Host: And that was my first limit: 150,000 tokens.
Host: One day later, I raised it to 400,000. The reason in the pull request: too low.
Host: There was no table like this one behind it. And this one is only an example.
Host: But it says something useful. Having a limit is the big step.
Host: The exact number matters less.

## Move the check
[code batch_hook.txt 1-9 hl 3-3 | batch_hook.txt: an example, not merged]
Host: So let's move the alarm. Claude Code has an event for that.
Host: It's called post tool batch.
Host: It runs when the tools are done, and before the next model call.
Host: That's exactly the gap that we need.
[points Before you copy this | The hook writes the name of its event: change it | It also runs inside subagents: stop there | It starts a program at every step | Not tested in a live session | source late-warning.md]
Host: But don't just copy the entry. There are two traps.
Host: The hook puts the name of its event in the answer. That has to change, too.
Host: And hooks also run inside subagents, the helpers of the main agent.
Host: They have their own context. So there, the hook should stop at once.
Host: And this version is a sketch. It hasn't run in a live session yet.
Host: It also has a price. The hook starts a small program at every step.
Host: The script reads only the end of the file, so that's quick. But it isn't free.
Host: If that bothers you, check on every tenth step.
Host: Then you're at most ten calls late, and not sixty.
[points Or let it stand on the screen | Claude Code has a status line | It updates with every new reply | The sum of the three fields is already in there | total_input_tokens, and a percentage | source the Claude Code documentation]
Host: There's also a way with no hook at all. The status line.
Host: It's a line at the bottom, and a small script of yours fills it.
Host: It updates with every new reply, also in the middle of a task.
Host: And you don't have to add anything up. The sum is there, ready to use.
Host: So why keep a hook? Because the line is only for your eyes.
Host: If you're getting coffee, nobody reads it.
Host: A hook can also tell the model. And the model can finish, and suggest a break.

## Should it stop the agent?
[points My view | Put the check where the number grows | Let it warn, not stop | Pick any sane limit first, tune it later | Limit: for real money, a warning is not enough | source my own view]
Host: This is not only about agents. A lot of checks have this shape.
Host: A disk check that runs once a night. A cost report that comes on Monday.
Host: Each one is correct, at the moment when it looks.
Host: And each one has a blind time, until the next look.
Host: So for any check, there are two questions. Is the number right?
Host: And how much can happen before it looks again?
Host: Here's my view. Put a check where the number grows.
Host: The context grows after each call. So look after each call.
Host: And let it warn, not stop.
Host: In the middle of a repair, a forced summary can lose the one detail you need.
Host: But that has a limit. A context that's too big is only slow and expensive.
Host: If an agent spends real money on every step, I'd want a hard stop.
Host: There, a warning is not enough.
[points What this test can't show | The sessions are made up, with equal steps | The dollars are list prices of the API | Nobody measured what a summary forgets | By default, Claude Code compacts before 400000 | source late-warning.md]
Host: And please read the numbers for what they are.
Host: The sessions are made up. Real steps are not all the same size.
Host: The dollars are API prices. With a subscription, you don't pay by the token.
Host: And what does a summary forget? The table doesn't show that at all.
Host: And once more: with the default setting, Claude Code compacts before 400,000.
Host: To see your own setting, type slash autocompact.

## How late is yours?
[points Your turn | A check at each prompt, limit 200000 | One task: 30 calls | 4000 new tokens per call | How late can the warning come?]
Host: One for you. The limit is 200,000, and the check runs at each prompt.
Host: One task has 30 calls, and each call adds 4,000 tokens.
Host: How late can the warning come? [pause 8]
Host: 30 times 4,000. So up to 120,000 tokens late.
Host: The script, the hook and the fact check are linked in the description.
Host: And if you have an alarm of your own, ask it one question.
Host: Not only what it measures. When does it look?
