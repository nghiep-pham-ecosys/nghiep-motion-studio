# Fact check: Claude Code Context Window: A Warning 177k Tokens Late

Reviewed-by:
Date: 2027-01-06
Narration: e7c7caf8d3d0
Re-checked: 2026-12-28 a second Claude Code agent, not the writer (the text of commit 964d5a4; it made the corrections itself)

Draft of 2026-12-28, by the writer. A ticked line was compared with its source on 2026-12-28. A second agent checked every line and
ran the script again the same day, and corrected the text. The opinion lines wait for Nghiep.

Source: the study lesson late-warning.md, built from the merged work `ecosys-context-watch` and `ecosys-context-watch-400k` (ecosys pull
requests 185 and 191). The lab-to-prod post of 2027-01-06 ("input_tokens is not your context") uses the same work.

Run on 2026-12-28 at commit d6c2d9c of the ecosys repository, Python 3.12: `late_warning.py` (its output equals late_warning.expected).

How it is new: no earlier video used these pull requests. The post explains which three numbers to add. The video asks when the hook looks,
measures the delay with the merged hook, and puts a price on it.

Read these first:

- NEW, and in no post, pull request or test: the delay (up to 177,000 tokens), the cost table and `late_warning.py`. They were made by a coding agent on
  2026-12-28 for this video. The hook was not changed and no issue was opened. If the hook is moved to another event before
  2027-01-06, the video is still right about pull requests 185 and 191.
- "In a test, it spoke at 577,000" is a test with made-up sessions, not a real session of the author. The video says so in
  the first lines, before the results and in the limits, and the description says it in the first lines.
- 577,000 is the worst of 20 starting points. The earliest warning of the same kind of session comes at 401,000. Both are on the card.
- Claude Code also runs UserPromptSubmit on turns that it starts itself, such as a background subagent that reports back. Then the hook looks more
  often than the test assumes. This is in late-warning.md, not in the voice.
- The PostToolBatch entry is an example. It is not merged and was not tried in a live session. The video says so.
- The cost model compacts at once at the limit. The merged hook only warns. The price of the answers is left out of all three rows.
- CORRECTED by the second agent: the draft said that Claude Code compacts by itself only near the end of the window. The page model-config says that
  on current models with a native 1M window the default is 400K, and that compaction then runs at about 367K. So with the default setting
  this warning hardly ever comes, and the test is about sessions with a larger auto-compact window. The video now says so before the
  results and in the limits. It does not say which setting Nghiep uses.

- [x] Code cards: hook_excerpt.py lines 4-10 and 13-19 equal context-watch.py lines 31, 74-76 and 151-156 at d6c2d9c, apart from the comments - source: https://github.com/nghiep-pham-ecosys/ecosys/blob/main/.claude/hooks/context-watch.py (compared by script with `git show d6c2d9c`)
- [x] Code cards: late_warning.py lines 32-37 and 46-54, and batch_hook.txt lines 1-9, shown unchanged - source: late_warning.py:32
- [x] Output cards: late_warning.expected lines 1-5, 6-9 and 11-14 equal a fresh run - source: late_warning.expected:1
- [x] The hook warns from 400,000 tokens, then once per 50,000 more, and never blocks - source: https://github.com/nghiep-pham-ecosys/ecosys/pull/191 ("the warning now starts at 400k (then 450k, 500k, ...)") and https://github.com/nghiep-pham-ecosys/ecosys/pull/185 ("Never blocks, always exits 0")
- [x] In the test the hook spoke at 577,000 at the latest, 177,000 over the limit - source: late_warning.expected:5
- [x] The number is right to the last token - source: `last_context` of the merged hook, called on 2026-12-28 with a record of 577,000 tokens, returns 577000; the message rounds it to thousands
- [x] The hook runs when a prompt is submitted, once, before Claude works on it - source: https://code.claude.com/docs/en/hooks ("When a prompt is submitted, before Claude processes it")
- [x] Everything in the request counts as context: system prompt, tool definitions, messages and tool results - source: https://platform.claude.com/docs/en/build-with-claude/context-windows ("Everything in the request counts toward the context window")
- [x] Each new call sends the full conversation again - source: https://code.claude.com/docs/en/costs ("Claude Code sends your full conversation with every request")
- [x] input_tokens counts only what comes after the last cache breakpoint; the total is the sum of three fields - source: https://platform.claude.com/docs/en/build-with-claude/prompt-caching ("total_input_tokens = cache_read_input_tokens + cache_creation_input_tokens + input_tokens")
- [x] 3 + 0 + 212,000 = 212,003 is an example, not a measurement - source: late-warning.md:29 (the toy record of the post of 2027-01-06)
- [x] The hook takes the last reply of the main session and skips subagent records - source: https://github.com/nghiep-pham-ecosys/ecosys/pull/185 ("sums input + cache creation + cache read of the last main-thread reply")
- [x] The worst delay is one whole task: 60 x 3,000 = 180,000 - source: arithmetic; late_warning.expected:5 stays under it (177,000)
- [x] The test runs the real hook as a program, with a transcript that the script writes - source: late_warning.py:32-37
- [x] Three kinds of sessions, 20 starting points each, from 40,000 to 116,000 tokens - source: late_warning.py:16
- [x] Short questions: 402,000 each time; a normal task of 15 calls: up to 442,000; a long task: 401,000 to 577,000, with 60 calls at the limit or over it (the script counts from 400,000 on) - source: late_warning.expected:3-5
- [x] The same hook after each call: 402,000 at the latest - source: late_warning.expected:7-9
- [x] By hand, start at 40,000: 217,000, 397,000 and 577,000 after the first, second and third prompt; the third prompt starts at 400,000 - source: arithmetic (40,000 + 59 x 3,000; then 180,000 more for each prompt)
- [x] 397,000 is 99 percent of 400,000 - source: arithmetic (99.25)
- [x] Claude Opus 5.5: $0.20 per million cached tokens read, $5 for a 5-minute cache write, $20 for output - source: https://platform.claude.com/docs/en/about-claude/pricing
- [x] One call reads 60,000 tokens for about 1 cent and 577,000 for about 12 cents - source: arithmetic (1.2 and 11.5 cents)
- [x] 300 calls: $35.01 with no limit, $18.51 with 400,000 and $15.40 with 150,000; more than 152 million tokens read with no limit; 2 and 10 compactions - source: late_warning.expected:12-14
- [x] The session never holds more than one million tokens at a time - source: arithmetic (60,000 + 299 x 3,000 = 957,000)
- [x] With 150,000 you read half as many tokens as with 400,000, and save about 3 dollars more - source: late_warning.expected:13-14 (33.2 of 65.8 million; 18.51 - 15.40 = 3.11)
- [x] A cache write costs 25 times as much as a read - source: https://platform.claude.com/docs/en/about-claude/pricing (Claude Opus 5.5: $5 and $0.20)
- [x] Compaction replaces the conversation with a summary, and the cache is written again - source: https://code.claude.com/docs/en/prompt-caching ("after `/compact` or automatic compaction its cache is rebuilt")
- [x] The first limit was 150,000, and it went to 400,000 one day later, with the reason "too low" - source: https://github.com/nghiep-pham-ecosys/ecosys/pull/191 ("150k is too low"; merged 2026-12-22, pull request 185 merged 2026-12-21; neither has a cost table)
- [x] PostToolBatch runs when the tools are done and before the next model call - source: https://code.claude.com/docs/en/hooks ("After a full batch of parallel tool calls resolves, before the next model call")
- [x] The hook writes the event name into its answer - source: hook_excerpt.py:19
- [x] Hooks also run inside subagents - source: https://code.claude.com/docs/en/hooks ("Hooks from settings files, managed policy settings, and plugins also run inside subagents"; the input then carries `agent_id`)
- [x] The hook reads only the end of the transcript - source: https://github.com/nghiep-pham-ecosys/ecosys/pull/185 ("reads the tail of the transcript"; at most 2 MiB)
- [x] The status line runs a script of the user, updates with each new assistant message, and gets the sum and a percentage ready-made - source: https://code.claude.com/docs/en/statusline ("A new assistant message arrives"; "`total_input_tokens` is the sum of `input_tokens`, `cache_creation_input_tokens`, and `cache_read_input_tokens`")
- [x] A hook can also tell the model something - source: https://code.claude.com/docs/en/hooks (`additionalContext`) and hook_excerpt.py:19
- [x] By default, on models with a 1M window, Claude Code compacts by itself at about 367,000 tokens, so before 400,000; a larger window is a setting - source: https://code.claude.com/docs/en/model-config ("On `auto` at 400K, compaction runs at about 367K tokens"; "To use the full 1M, set the window yourself"; the page also names cases that run past 400K by default)
- [x] `/autocompact` shows the setting of the session - source: https://code.claude.com/docs/en/model-config ("To check your session's auto-compact window, run `/autocompact` with no value")
- [x] The price of the answers is left out and is the same in every row - source: late_warning.py:57-67 (only reads, cache writes and the summaries are counted; the same 300 calls in each row)
- [x] Quiz: 30 x 4,000 = 120,000 - source: arithmetic
- [ ] Opinion of the author: put the check where the number grows, so look after each call, and let it warn, not stop, because a forced summary in the middle of a repair can lose the one detail you need; the limit is that a context that is too big is only slow and expensive, and for an agent that spends real money on every step he would want a hard stop - source: the author; new for this video. Waiting for Nghiep
- [ ] Opinion of the author: having any limit is the big step, and the exact number matters less - source: the author; follows from late_warning.expected:12-14, for one made-up session. Waiting for Nghiep
- [ ] Opinion of the author: for any check there are two questions, is the number right, and how much can happen before it looks again - source: the author; new for this video. Waiting for Nghiep
