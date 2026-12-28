# Lesson 2027-01-06: The context warning has the right number, and comes up to 177,000 tokens late

The merged work behind this lesson: `ecosys-context-watch` and `ecosys-context-watch-400k` in the lab-to-prod work ledger, pull requests 185
and 191 of the ecosys repository, merged on 2026-12-21 and 2026-12-22. https://github.com/nghiep-pham-ecosys/ecosys/pull/185 ,
https://github.com/nghiep-pham-ecosys/ecosys/pull/191

The lab-to-prod post of the same day ("input_tokens is not your context") explains which numbers to add up. This lesson asks the next
question: when does the warning come? `late_warning.py` was written for this video on 2026-12-28. It feeds made-up sessions to the merged
hook, which was not changed.

The links were opened on 2026-12-28.

## Concept

- **Context:** everything that the model reads for one call: rules, tool definitions, the conversation and every tool result.
  https://platform.claude.com/docs/en/build-with-claude/context-windows
- **Three input fields:** with prompt caching, `input_tokens` counts only what comes after the last cache breakpoint. The whole input is
  cache_read_input_tokens + cache_creation_input_tokens + input_tokens.
  https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- **Hook:** a command that Claude Code runs at a fixed moment. `UserPromptSubmit` runs "when a prompt is submitted, before Claude processes it".
  `PostToolBatch` runs "after a full batch of parallel tool calls resolves, before the next model call".
  https://code.claude.com/docs/en/hooks
- **Compaction:** the old conversation is replaced by a summary. https://code.claude.com/docs/en/prompt-caching

## Worked example

### The number

The hook reads the usage record of the last reply in the main session, and adds the three fields. Example: 3 tokens of input_tokens, 0 written to the
cache and 212,000 read from it. input_tokens alone says 3. The context is 212,003. The hook warns at 400,000 tokens, and then once per
50,000 more. The first limit was 150,000. Pull request 191 moved it to 400,000 one day later, with the reason "150k is too low".

### The moment

The hook runs when a prompt is submitted. After one prompt, the model can make many calls: it reads a file, runs a test, edits, and
runs the test again. No prompt comes in between, so the hook does not run.

The script plays 20 sessions of each kind. They start with 40,000 to 116,000 tokens, in steps of 4,000. The same hook runs at two moments:

| Kind | Calls per prompt | New tokens per call | At each prompt: warned at | Calls over the limit | After each call: warned at |
|---|---|---|---|---|---|
| short questions | 2 | 2,000 | 402,000 | 2 | 400,000 |
| a normal task | 15 | 3,000 | 400,000 to 442,000 | at most 15 | 400,000 to 402,000 |
| a long task | 60 | 3,000 | 401,000 to 577,000 | at most 60 | 400,000 to 402,000 |

In short: limit 400k, short questions 402k, a long task up to 577k. That is 177,000 tokens over the limit. The rule: the worst delay is one
whole task, that is the calls of one prompt times the new tokens per
call. 60 x 3,000 = 180,000 tokens.

The sessions may grow up to 1 million tokens. That is a setting. By default, on models with a native 1M window, Claude Code compacts on its own at
about 367,000 tokens (the setting `auto`, a window of 400K). Then the context hardly ever reaches 400,000, and this warning stays silent. With
`/autocompact 1M` it compacts at about 967,000. The page names a few cases that run past 400K by default, such as versions before 2.1.334.
https://code.claude.com/docs/en/model-config

The worst of the 20 long sessions, step by step. It starts at 40,000 tokens. The 60th call has 40,000 + 59 x 3,000 = 217,000. After the second
prompt it is 397,000: 99 percent of the limit, 3,000 under it, so the hook is silent, and that is correct. The first call of the third
prompt has 400,000. 59 more
calls follow. The next check comes with the fourth prompt, and the last reply had 577,000.

A check on every tenth call would be at most ten calls late. (The hook reads at most the last 2 MiB of the transcript, so one check is quick.)

### What the delay costs

Every call reads the whole context again. At $0.20 per million cached tokens (Claude Opus 5.5), one call with 577,000 tokens costs about 12
cents for reading, and one call with 60,000 tokens about 1 cent. https://platform.claude.com/docs/en/about-claude/pricing

A made-up session of 300 calls, starting at 60,000 tokens, 3,000 new tokens per call, with a compaction as soon as the limit is reached:

| Limit | Tokens read | Compactions | Dollars |
|---|---|---|---|
| none | 152,550,000 | 0 | 35.01 |
| 400,000 | 65,807,000 | 2 | 18.51 |
| 150,000 | 33,243,000 | 10 | 15.40 |

The answers of the 300 calls are left out of the dollars. They cost the same in every row.

Without a limit, the session reads more than 152 million tokens, although the context never holds more than 1 million (957,000 in the last
call). Any limit saves a lot: 18 and a half dollars in place of 35. The step from 400,000 down to 150,000 halves the tokens again, but saves
only 3 dollars more. Each
compaction writes a summary (5,000 tokens here) and then writes the short context (65,000 tokens) into the cache again, and a cache write
costs 25 times as much as a read.

### Check between two calls

`PostToolBatch` runs between two model calls. An example entry for the settings is in batch_hook.txt. It is an example and is not merged. Two things have
to change first: the hook writes the event name `UserPromptSubmit` into its answer, and it should stop when the input has an `agent_id`,
because hooks of the settings also run inside subagents. It was not tested in a live session.

A simpler way: the status line. Claude Code updates it when a new assistant message arrives, and gives it the sum of the three fields
ready-made, as `context_window.total_input_tokens`, and a percentage (of the auto-compact window, not of the whole context window). https://code.claude.com/docs/en/statusline

## Edge cases

- The sessions are made up. Real calls do not all bring the same number of new tokens.
- The dollars are list prices for the API, with cache writes for 5 minutes. A subscription is not billed per token.
- The model compacts at once at the limit, and rewrites everything after it. In reality a part of the start can stay in the cache.
- The general pattern: a check has a blind time until it looks again. A nightly disk check and a weekly cost report have it too.
- The script does not say what a compaction loses. A summary leaves things out.
- Claude Code also runs `UserPromptSubmit` on turns that it starts itself, for example when a background subagent reports back. Then the
  hook gets more chances.
- The transcript is written asynchronously and may lag, so a hook can see a number that is one reply old.
- With the default setting, Claude Code compacts before 400,000 tokens. A warning at 400,000 only makes sense on a model with a 1M window, and
  with a larger auto-compact window. `/autocompact` without a value shows the window of the session.

## Quiz

1. A hook runs at each prompt and warns at 200,000 tokens. One task has 30 calls with 4,000 new tokens each. How late can the warning come?
   Answer: about 30 x 4,000 = 120,000 tokens late, so near 320,000.
2. input_tokens says 3. What else do you add to get the context?
   Answer: the tokens written to the cache and the tokens read from it.
3. Why does a very low limit not save much more money?
   Answer: every compaction writes a summary and a new cache, and a cache write is 25 times the price of a read.
